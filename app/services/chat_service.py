import json

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.chat_log import ChatLog
from app.models.pet import Pet
from app.models.user import User
from app.schemas.pet_chat import (
    PetChatData,
    PetChatHistoryData,
    PetChatHistoryItem,
    PetChatRequest,
)
from app.services.ai_chat_service import generate_pet_reply_with_fallback
from app.services.pet_state_service import clamp_state_value, derive_state

ASSISTANT_ROLE = "assistant"
USER_ROLE = "user"
CONTEXT_LIMIT = 6


def _estimate_token_count(text: str) -> int:
    return max(1, len(text) // 4)


def _get_pet_for_user(user_id: int, db: Session, pet_id: int | None = None) -> Pet:
    if pet_id is not None:
        pet = db.scalar(select(Pet).where(Pet.id == pet_id, Pet.user_id == user_id))
        if pet is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found.")
        return pet

    pet = db.scalar(select(Pet).where(Pet.user_id == user_id).order_by(Pet.id.desc()))
    if pet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No pet found for current user.")
    return pet


def _load_recent_context(user_id: int, pet_id: int, db: Session) -> list[dict[str, str]]:
    rows = db.scalars(
        select(ChatLog)
        .where(ChatLog.user_id == user_id, ChatLog.pet_id == pet_id)
        .order_by(ChatLog.id.desc())
        .limit(CONTEXT_LIMIT)
    ).all()
    context: list[dict[str, str]] = []
    for row in reversed(rows):
        context.append({"role": row.role, "content": row.content})
    return context


def _build_assistant_payload(
    message: str,
    reply: str,
    emotion: str,
    mood_impact: int,
) -> dict[str, str | int]:
    return {
        "message": message,
        "reply": reply,
        "emotion": emotion,
        "moodImpact": mood_impact,
    }


def send_chat_message(payload: PetChatRequest, current_user: User, db: Session) -> PetChatData:
    clean_message = payload.message.strip()
    if not clean_message:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty.")

    pet = _get_pet_for_user(current_user.id, db, payload.pet_id)
    state = derive_state(pet.intimacy, pet.mood, pet.condition)
    recent_context = _load_recent_context(current_user.id, pet.id, db)
    ai_result = generate_pet_reply_with_fallback(
        message=clean_message,
        pet_name=pet.name,
        pet_type=pet.species,
        relationship_stage=state.relationship_stage,
        mood_stage=state.mood_stage,
        recent_context=recent_context,
    )

    user_log = ChatLog(
        user_id=current_user.id,
        pet_id=pet.id,
        role=USER_ROLE,
        content=clean_message,
        token_count=_estimate_token_count(clean_message),
    )
    assistant_payload = _build_assistant_payload(
        message=clean_message,
        reply=ai_result.reply,
        emotion=ai_result.emotion,
        mood_impact=ai_result.mood_impact,
    )
    assistant_log = ChatLog(
        user_id=current_user.id,
        pet_id=pet.id,
        role=ASSISTANT_ROLE,
        content=json.dumps(assistant_payload, ensure_ascii=False),
        token_count=_estimate_token_count(ai_result.reply),
    )

    pet.mood = clamp_state_value(pet.mood + ai_result.mood_impact)
    db.add(user_log)
    db.add(assistant_log)
    db.add(pet)
    db.commit()
    db.refresh(assistant_log)

    return PetChatData(
        chatId=assistant_log.id,
        message=clean_message,
        reply=ai_result.reply,
        emotion=ai_result.emotion,
        moodImpact=ai_result.mood_impact,
    )


def _parse_assistant_log_content(raw_content: str) -> dict[str, str | int]:
    try:
        payload = json.loads(raw_content)
    except json.JSONDecodeError:
        return {"message": "", "reply": raw_content, "emotion": "warm", "moodImpact": 1}

    message = payload.get("message", "")
    reply = payload.get("reply", "")
    emotion = payload.get("emotion", "warm")
    mood_impact = int(payload.get("moodImpact", 1))
    return {"message": message, "reply": reply, "emotion": emotion, "moodImpact": mood_impact}


def get_chat_history(
    current_user: User,
    db: Session,
    pet_id: int | None = None,
    page: int = 1,
    page_size: int = 20,
) -> PetChatHistoryData:
    pet = _get_pet_for_user(current_user.id, db, pet_id)
    safe_page = max(1, page)
    safe_page_size = min(max(1, page_size), 100)
    offset = (safe_page - 1) * safe_page_size

    total = db.scalar(
        select(func.count())
        .select_from(ChatLog)
        .where(
            ChatLog.user_id == current_user.id,
            ChatLog.pet_id == pet.id,
            ChatLog.role == ASSISTANT_ROLE,
        )
    )
    rows = db.scalars(
        select(ChatLog)
        .where(
            ChatLog.user_id == current_user.id,
            ChatLog.pet_id == pet.id,
            ChatLog.role == ASSISTANT_ROLE,
        )
        .order_by(ChatLog.id.desc())
        .offset(offset)
        .limit(safe_page_size)
    ).all()

    history: list[PetChatHistoryItem] = []
    for row in rows:
        payload = _parse_assistant_log_content(row.content)
        history.append(
            PetChatHistoryItem(
                chatId=row.id,
                message=str(payload["message"]),
                reply=str(payload["reply"]),
                emotion=str(payload["emotion"]),
                moodImpact=int(payload["moodImpact"]),
                createdAt=row.created_at,
            )
        )

    return PetChatHistoryData(
        history=history,
        page=safe_page,
        pageSize=safe_page_size,
        total=total or 0,
    )
