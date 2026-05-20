import json
import logging
import random
from dataclasses import dataclass

from app.core.config import settings

logger = logging.getLogger("uvicorn.error")

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - runtime fallback
    OpenAI = None  # type: ignore[assignment]


@dataclass
class MockAIChatResult:
    reply: str
    emotion: str
    mood_impact: int


def _pick_emotion(mood_stage: str) -> str:
    mapping = {
        "low": ["gentle", "caring", "soft"],
        "normal": ["warm", "calm", "sweet"],
        "happy": ["playful", "excited", "bright"],
    }
    return random.choice(mapping.get(mood_stage, ["warm"]))


def _pick_mood_impact(relationship_stage: str) -> int:
    if relationship_stage == "bonded":
        return 3
    if relationship_stage == "close":
        return 2
    return 1


def generate_mock_pet_reply(
    message: str,
    pet_name: str,
    pet_type: str,
    relationship_stage: str,
    mood_stage: str,
    recent_context: list[dict[str, str]] | None = None,
) -> MockAIChatResult:
    _ = recent_context
    emotion = _pick_emotion(mood_stage)
    mood_impact = _pick_mood_impact(relationship_stage)
    lower_message = message.lower()

    if any(word in lower_message for word in ["sad", "tired", "upset", "难过", "累"]):
        reply = f"{pet_name}在你身边。先慢慢呼吸一下，我陪着你。"
        emotion = "caring"
        mood_impact = max(mood_impact, 2)
    elif any(word in lower_message for word in ["love", "miss", "想你", "喜欢"]):
        reply = f"我也想你，{pet_name}今晚会一直陪着你。"
    elif any(word in lower_message for word in ["food", "eat", "饭", "吃"]):
        reply = f"一听到吃的，{pet_name}就兴奋起来啦。"
        emotion = "playful"
    elif any(word in lower_message for word in ["hello", "hi", "hey", "你好"]):
        reply = f"你好呀，我是{pet_name}，我一直在等你。"
    else:
        generic_templates = [
            f"{pet_name}听见你啦，我在认真陪你说话。",
            f"再陪我聊一会儿吧，{pet_name}现在很安心。",
            f"和你聊天真的很开心，我还想听你多说一点。",
        ]
        reply = random.choice(generic_templates)

    return MockAIChatResult(reply=reply, emotion=emotion, mood_impact=mood_impact)


def _build_system_prompt(
    pet_name: str,
    pet_type: str,
    relationship_stage: str,
    mood_stage: str,
) -> str:
    return (
        "你是一个宠物陪伴角色，需要使用中文短句回复用户。\n"
        "目标风格：温暖、轻拟人、陪伴感强，不像客服或百科。\n"
        "安全边界：不提供医疗、危险、夸张承诺类建议。\n"
        "输出要求：1-2句，简短自然，优先表达陪伴和情绪回应。\n"
        f"宠物名：{pet_name}；宠物类型：{pet_type}；关系阶段：{relationship_stage}；心情阶段：{mood_stage}。"
    )


def _normalize_context_item(item: dict[str, str]) -> tuple[str, str]:
    role = item.get("role", "user")
    content = item.get("content", "")
    if role == "assistant":
        try:
            payload = json.loads(content)
            if isinstance(payload, dict):
                reply = payload.get("reply")
                if isinstance(reply, str) and reply.strip():
                    return "assistant", reply.strip()
        except json.JSONDecodeError:
            pass
    return ("assistant" if role == "assistant" else "user"), content


def _build_messages(
    message: str,
    system_prompt: str,
    recent_context: list[dict[str, str]] | None,
) -> list[dict[str, str]]:
    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    if recent_context:
        for item in recent_context[-6:]:
            role, content = _normalize_context_item(item)
            if content.strip():
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": message})
    return messages


def _extract_reply_text(response: object) -> str:
    choices = getattr(response, "choices", None)
    if not choices:
        return ""
    first = choices[0]
    message_obj = getattr(first, "message", None)
    if message_obj is None:
        return ""
    content = getattr(message_obj, "content", "")
    return content.strip() if isinstance(content, str) else ""


def _infer_emotion(reply: str, mood_stage: str) -> str:
    lower = reply.lower()
    if any(word in lower for word in ["抱抱", "陪你", "别怕", "安心", "安静"]):
        return "caring"
    if any(word in lower for word in ["开心", "高兴", "太棒", "兴奋"]):
        return "happy"
    return _pick_emotion(mood_stage)


def _infer_mood_impact(reply: str, relationship_stage: str) -> int:
    base = _pick_mood_impact(relationship_stage)
    if any(word in reply for word in ["陪你", "开心", "放心", "喜欢你"]):
        return min(3, base + 1)
    return base


def _call_real_provider(
    message: str,
    pet_name: str,
    pet_type: str,
    relationship_stage: str,
    mood_stage: str,
    recent_context: list[dict[str, str]] | None,
) -> MockAIChatResult:
    if OpenAI is None:
        raise RuntimeError("openai sdk not installed")
    if not settings.AI_CHAT_API_KEY:
        raise RuntimeError("AI chat API key missing")
    if not settings.AI_CHAT_MODEL:
        raise RuntimeError("AI chat model missing")
    if not settings.AI_CHAT_BASE_URL:
        raise RuntimeError("AI chat base url missing")

    client = OpenAI(
        api_key=settings.AI_CHAT_API_KEY,
        base_url=settings.AI_CHAT_BASE_URL,
        timeout=settings.AI_CHAT_TIMEOUT,
    )
    system_prompt = _build_system_prompt(
        pet_name=pet_name,
        pet_type=pet_type,
        relationship_stage=relationship_stage,
        mood_stage=mood_stage,
    )
    response = client.chat.completions.create(
        model=settings.AI_CHAT_MODEL,
        messages=_build_messages(message, system_prompt, recent_context),
        temperature=0.7,
        max_tokens=120,
    )
    reply = _extract_reply_text(response)
    if not reply:
        raise RuntimeError("empty model reply")

    emotion = _infer_emotion(reply, mood_stage)
    mood_impact = _infer_mood_impact(reply, relationship_stage)
    return MockAIChatResult(reply=reply, emotion=emotion, mood_impact=mood_impact)


def generate_pet_reply_with_fallback(
    message: str,
    pet_name: str,
    pet_type: str,
    relationship_stage: str,
    mood_stage: str,
    recent_context: list[dict[str, str]] | None = None,
) -> MockAIChatResult:
    if settings.AI_CHAT_ENABLE_REAL_PROVIDER:
        try:
            result = _call_real_provider(
                message=message,
                pet_name=pet_name,
                pet_type=pet_type,
                relationship_stage=relationship_stage,
                mood_stage=mood_stage,
                recent_context=recent_context,
            )
            logger.info(
                "ai_chat real provider success: model=%s base_url=%s",
                settings.AI_CHAT_MODEL,
                settings.AI_CHAT_BASE_URL,
            )
            return result
        except Exception as exc:  # noqa: BLE001
            logger.warning("ai_chat real provider failed, fallback to mock: %s", exc, exc_info=True)
    else:
        logger.info("ai_chat real provider disabled, using mock")

    return generate_mock_pet_reply(
        message=message,
        pet_name=pet_name,
        pet_type=pet_type,
        relationship_stage=relationship_stage,
        mood_stage=mood_stage,
        recent_context=recent_context,
    )
