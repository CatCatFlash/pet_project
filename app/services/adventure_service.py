import json
import math
import random
from datetime import datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.adventure_log import AdventureLog
from app.models.pet import Pet
from app.models.user import User
from app.schemas.pet_adventure import AdventureResultData, AdventureStartData, AdventureStartRequest
from app.schemas.pet_interaction import InteractionStateUpdate
from app.services.pet_state_service import clamp_state_value, derive_state

RUNNING_STATUS = "running"
SUCCESS_STATUS = "success"
RESULT_TYPES = ("happy", "gift", "dialogue", "normal")

RESULT_EFFECTS: dict[str, dict[str, int | str]] = {
    "happy": {
        "intimacy_delta": 3,
        "mood_delta": 4,
        "condition_delta": 1,
        "message": "Your pet came back smiling with bright eyes.",
    },
    "gift": {
        "intimacy_delta": 4,
        "mood_delta": 2,
        "condition_delta": 2,
        "message": "Your pet brought back a tiny gift for you.",
    },
    "dialogue": {
        "intimacy_delta": 2,
        "mood_delta": 3,
        "condition_delta": 0,
        "message": "Your pet met a new friend and learned a cute story.",
    },
    "normal": {
        "intimacy_delta": 1,
        "mood_delta": 1,
        "condition_delta": 0,
        "message": "A calm walk outside, safe and steady.",
    },
}


def _now() -> datetime:
    return datetime.utcnow()


def _get_target_pet(user_id: int, db: Session, pet_id: int | None = None) -> Pet:
    if pet_id is not None:
        pet = db.scalar(select(Pet).where(Pet.id == pet_id, Pet.user_id == user_id))
        if pet is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found.")
        return pet

    pet = db.scalar(select(Pet).where(Pet.user_id == user_id).order_by(Pet.id.desc()))
    if pet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No pet found for current user.")
    return pet


def _build_running_payload(start_at: datetime, end_at: datetime) -> dict[str, str]:
    return {
        "status": RUNNING_STATUS,
        "startAt": start_at.isoformat(),
        "endAt": end_at.isoformat(),
    }


def _parse_payload(summary: str | None) -> dict:
    if not summary:
        return {}
    try:
        data = json.loads(summary)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def _serialize_payload(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


def _build_state_update(delta: dict[str, int]) -> InteractionStateUpdate:
    return InteractionStateUpdate(
        intimacyDelta=delta["intimacy_delta"],
        moodDelta=delta["mood_delta"],
        conditionDelta=delta["condition_delta"],
    )


def start_adventure(payload: AdventureStartRequest, current_user: User, db: Session) -> AdventureStartData:
    pet = _get_target_pet(current_user.id, db, payload.pet_id)
    start_at = _now()
    end_at = start_at + timedelta(seconds=payload.duration_seconds)
    log = AdventureLog(
        user_id=current_user.id,
        pet_id=pet.id,
        title="adventure:running",
        summary=_serialize_payload(_build_running_payload(start_at, end_at)),
        score=0,
        occurred_at=start_at,
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return AdventureStartData(
        adventureId=log.id,
        status=RUNNING_STATUS,
        startAt=start_at,
        endAt=end_at,
        countdownSeconds=payload.duration_seconds,
    )


def _get_adventure_log(current_user: User, db: Session, adventure_id: int | None = None) -> AdventureLog:
    if adventure_id is not None:
        log = db.scalar(
            select(AdventureLog).where(
                AdventureLog.id == adventure_id,
                AdventureLog.user_id == current_user.id,
            )
        )
        if log is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Adventure record not found.")
        return log

    log = db.scalar(
        select(AdventureLog)
        .where(AdventureLog.user_id == current_user.id)
        .order_by(AdventureLog.id.desc())
    )
    if log is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No adventure record found.")
    return log


def _settle_adventure(log: AdventureLog, pet: Pet, db: Session) -> AdventureResultData:
    payload = _parse_payload(log.summary)
    start_at = datetime.fromisoformat(payload.get("startAt", _now().isoformat()))
    end_at = datetime.fromisoformat(payload.get("endAt", _now().isoformat()))

    result_type = random.choice(RESULT_TYPES)
    effect = RESULT_EFFECTS[result_type]
    delta = {
        "intimacy_delta": int(effect["intimacy_delta"]),
        "mood_delta": int(effect["mood_delta"]),
        "condition_delta": int(effect["condition_delta"]),
    }

    before_intimacy = pet.intimacy
    before_mood = pet.mood
    before_condition = pet.condition
    pet.intimacy = clamp_state_value(before_intimacy + delta["intimacy_delta"])
    pet.mood = clamp_state_value(before_mood + delta["mood_delta"])
    pet.condition = clamp_state_value(before_condition + delta["condition_delta"])

    actual_delta = {
        "intimacy_delta": pet.intimacy - before_intimacy,
        "mood_delta": pet.mood - before_mood,
        "condition_delta": pet.condition - before_condition,
    }
    state_update = _build_state_update(actual_delta)
    derived_state = derive_state(pet.intimacy, pet.mood, pet.condition)
    finished_at = _now()

    settled_payload = {
        "status": SUCCESS_STATUS,
        "resultType": result_type,
        "message": str(effect["message"]),
        "startAt": start_at.isoformat(),
        "endAt": end_at.isoformat(),
        "finishedAt": finished_at.isoformat(),
        "stateUpdate": state_update.model_dump(by_alias=True),
        "derivedState": derived_state.model_dump(by_alias=True),
    }
    log.title = f"adventure:{result_type}"
    log.summary = _serialize_payload(settled_payload)
    log.score = int(actual_delta["intimacy_delta"] + actual_delta["mood_delta"] + actual_delta["condition_delta"])
    log.occurred_at = finished_at
    db.add(log)
    db.add(pet)
    db.commit()

    return AdventureResultData(
        adventureId=log.id,
        status=SUCCESS_STATUS,
        resultType=result_type,
        message=str(effect["message"]),
        startAt=start_at,
        endAt=end_at,
        finishedAt=finished_at,
        etaSeconds=0,
        stateUpdate=state_update,
        derivedState=derived_state,
    )


def get_adventure_result(
    current_user: User,
    db: Session,
    adventure_id: int | None = None,
) -> AdventureResultData:
    log = _get_adventure_log(current_user, db, adventure_id)
    pet = _get_target_pet(current_user.id, db, log.pet_id)

    payload = _parse_payload(log.summary)
    status_value = str(payload.get("status", RUNNING_STATUS))
    start_at = datetime.fromisoformat(payload.get("startAt", _now().isoformat()))
    end_at = datetime.fromisoformat(payload.get("endAt", _now().isoformat()))
    now = _now()

    if status_value == SUCCESS_STATUS:
        state_update_data = payload.get("stateUpdate") or {}
        derived_state_data = payload.get("derivedState") or {}
        state_update = (
            InteractionStateUpdate.model_validate(state_update_data) if state_update_data else None
        )
        derived_state = derive_state(pet.intimacy, pet.mood, pet.condition)
        if derived_state_data:
            try:
                derived_state = derive_state(
                    int(derived_state_data.get("intimacy", pet.intimacy)),
                    int(derived_state_data.get("mood", pet.mood)),
                    int(derived_state_data.get("condition", pet.condition)),
                )
            except (TypeError, ValueError):
                pass
        finished_raw = payload.get("finishedAt")
        finished_at = datetime.fromisoformat(finished_raw) if isinstance(finished_raw, str) else log.occurred_at
        return AdventureResultData(
            adventureId=log.id,
            status=SUCCESS_STATUS,
            resultType=payload.get("resultType"),
            message=payload.get("message"),
            startAt=start_at,
            endAt=end_at,
            finishedAt=finished_at,
            etaSeconds=0,
            stateUpdate=state_update,
            derivedState=derived_state,
        )

    if now < end_at:
        eta_seconds = max(1, math.ceil((end_at - now).total_seconds()))
        return AdventureResultData(
            adventureId=log.id,
            status=RUNNING_STATUS,
            resultType=None,
            message="Adventure is still running.",
            startAt=start_at,
            endAt=end_at,
            finishedAt=None,
            etaSeconds=eta_seconds,
            stateUpdate=None,
            derivedState=None,
        )

    return _settle_adventure(log, pet, db)
