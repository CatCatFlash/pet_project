import logging
import random

from fastapi import HTTPException, status
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.redis import get_redis_client
from app.core.security import create_access_token
from app.models.pet import Pet
from app.models.user import User
from app.schemas.auth import (
    LoginData,
    LoginRequest,
    SendCodeRequest,
    SessionInitData,
    SessionInitRequest,
    UserInfo,
)

logger = logging.getLogger(__name__)


def _code_key(mobile: str) -> str:
    return f"auth:verify_code:{mobile}"


def _has_pet(user_id: int, db: Session) -> bool:
    return db.scalar(select(Pet.id).where(Pet.user_id == user_id).limit(1)) is not None


def send_verify_code(payload: SendCodeRequest) -> None:
    try:
        redis_client = get_redis_client()
        code = f"{random.randint(0, 999999):06d}"
        redis_client.setex(_code_key(payload.mobile), settings.REDIS_CODE_EXPIRE_SECONDS, code)
        logger.info("mock verify code sent: mobile=%s code=%s", payload.mobile, code)
    except RedisError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Redis unavailable.") from exc


def login_with_verify_code(payload: LoginRequest, db: Session) -> LoginData:
    try:
        redis_client = get_redis_client()
        code_in_cache = redis_client.get(_code_key(payload.mobile))
    except RedisError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Redis unavailable.") from exc

    if not code_in_cache:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verify code does not exist or expired.")
    if code_in_cache != payload.verify_code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verify code is incorrect.")

    user = db.scalar(select(User).where(User.mobile == payload.mobile))
    if user is None:
        user = User(
            mobile=payload.mobile,
            nickname=f"user{payload.mobile[-4:]}",
            user_type="mobile",
            guest_id=None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif user.user_type == "guest":
        user.user_type = "mobile"
        db.add(user)
        db.commit()
        db.refresh(user)

    redis_client.delete(_code_key(payload.mobile))
    token = create_access_token(str(user.id))
    return LoginData(token=token, userInfo=UserInfo.model_validate(user), hasPet=_has_pet(user.id, db))


def init_guest_session(payload: SessionInitRequest, db: Session) -> SessionInitData:
    user = db.scalar(select(User).where(User.guest_id == payload.guest_id))
    if user is None:
        user = User(
            user_type="guest",
            guest_id=payload.guest_id,
            mobile=None,
            nickname=f"guest{payload.guest_id[-4:]}",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return SessionInitData(
        userId=user.id,
        guestId=user.guest_id or payload.guest_id,
        userType=user.user_type,
        hasPet=_has_pet(user.id, db),
    )


def get_profile_data(user: User, db: Session) -> LoginData:
    token = create_access_token(str(user.id))
    return LoginData(token=token, userInfo=UserInfo.model_validate(user), hasPet=_has_pet(user.id, db))
