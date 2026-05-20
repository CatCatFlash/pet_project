from fastapi import APIRouter, Body, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.core.security import get_current_user
from app.schemas.pet_adventure import AdventureStartRequest
from app.schemas.pet_chat import PetChatRequest
from app.schemas.pet_generation import PetCreateRequest, PetGenerateRequest
from app.schemas.pet_interaction import PetInteractRequest
from app.models.user import User
from app.schemas.pet_media import PetValidateRequest
from app.services.adventure_service import get_adventure_result, start_adventure
from app.services.chat_service import get_chat_history, send_chat_message
from app.services.interaction_service import interact_pet
from app.services.pet_home_service import get_pet_detail_data, get_pet_state_data
from app.services.pet_generate_service import (
    create_generate_task,
    create_pet_from_task,
    get_generate_result,
)
from app.services.pet_media_service import upload_pet_media, validate_pet_media

router = APIRouter(prefix="/pet", tags=["pet"])


@router.post("/upload")
def upload(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = upload_pet_media(file, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/validate")
def validate(
    payload: PetValidateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = validate_pet_media(payload, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/generate")
def generate(
    payload: PetGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = create_generate_task(payload, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.get("/generate/result")
def generate_result(
    task_id: int = Query(alias="taskId"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_generate_result(task_id, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/create")
def create_pet(
    payload: PetCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = create_pet_from_task(payload, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.get("/detail")
def pet_detail(
    pet_id: int | None = Query(default=None, alias="petId"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_pet_detail_data(current_user, db, pet_id)
    return ok(data=data.model_dump(by_alias=True))


@router.get("/state")
def pet_state(
    pet_id: int | None = Query(default=None, alias="petId"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_pet_state_data(current_user, db, pet_id)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/interact/pet")
def interact_by_petting(
    payload: PetInteractRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = interact_pet("pet", current_user, db, payload.pet_id if payload else None)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/interact/feed")
def interact_by_feeding(
    payload: PetInteractRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = interact_pet("feed", current_user, db, payload.pet_id if payload else None)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/interact/drink")
def interact_by_drinking(
    payload: PetInteractRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = interact_pet("drink", current_user, db, payload.pet_id if payload else None)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/chat")
def pet_chat(
    payload: PetChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = send_chat_message(payload, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.get("/chat/history")
def pet_chat_history(
    pet_id: int | None = Query(default=None, alias="petId"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, alias="pageSize", ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_chat_history(current_user, db, pet_id=pet_id, page=page, page_size=page_size)
    return ok(data=data.model_dump(by_alias=True))


@router.post("/interact/adventure/start")
def adventure_start(
    payload: AdventureStartRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    req = payload if payload is not None else AdventureStartRequest()
    data = start_adventure(req, current_user, db)
    return ok(data=data.model_dump(by_alias=True))


@router.get("/interact/adventure/result")
def adventure_result(
    adventure_id: int | None = Query(default=None, alias="adventureId"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_adventure_result(current_user, db, adventure_id=adventure_id)
    return ok(data=data.model_dump(by_alias=True))
