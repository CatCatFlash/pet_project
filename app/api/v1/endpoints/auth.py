from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.schemas.auth import LoginRequest, SendCodeRequest, SessionInitRequest
from app.services.auth_service import init_guest_session, login_with_verify_code, send_verify_code

router = APIRouter(prefix="/auth", tags=["auth"])
session_router = APIRouter(prefix="/session", tags=["session"])


@router.post("/send-code")
def send_code(payload: SendCodeRequest) -> dict:
    send_verify_code(payload)
    return ok()


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    data = login_with_verify_code(payload, db)
    return ok(data=data.model_dump(by_alias=True))


@session_router.post("/init")
def session_init(payload: SessionInitRequest, db: Session = Depends(get_db)) -> dict:
    data = init_guest_session(payload, db)
    return ok(data=data.model_dump(by_alias=True))
