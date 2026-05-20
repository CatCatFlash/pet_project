from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pet import Pet
from app.models.pet_generate_task import PetGenerateTask
from app.models.pet_media import PetMedia
from app.models.user import User
from app.schemas.pet_generation import (
    PetCreateData,
    PetCreateRequest,
    PetGenerateData,
    PetGenerateRequest,
    PetGenerateResultData,
)

MOCK_PREVIEW_IMAGE_URL = "https://mock-assets.local/pet/preview-default-style.png"


def _normalize_pet_type(pet_type: str) -> str:
    value = pet_type.strip().lower()
    if value in {"cat", "dog"}:
        return value
    return "cat"


def _get_media_for_user(media_id: int, user_id: int, db: Session) -> PetMedia:
    stmt = (
        select(PetMedia)
        .join(Pet, Pet.id == PetMedia.pet_id)
        .where(PetMedia.id == media_id, Pet.user_id == user_id)
    )
    media = db.scalar(stmt)
    if media is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media not found.")
    return media


def create_generate_task(payload: PetGenerateRequest, current_user: User, db: Session) -> PetGenerateData:
    media = _get_media_for_user(payload.media_id, current_user.id, db)
    task = PetGenerateTask(
        pet_id=media.pet_id,
        task_type="pet_generate",
        prompt=f"{payload.pet_type}:{payload.prompt or ''}",
        status="pending",
        result_url=None,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return PetGenerateData(taskId=task.id, status=task.status, previewImageUrl=MOCK_PREVIEW_IMAGE_URL)


def _advance_task_state(task: PetGenerateTask, db: Session) -> None:
    if task.status in {"success", "failed"}:
        return

    created_at = task.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    elapsed_seconds = (datetime.now(timezone.utc) - created_at).total_seconds()

    if elapsed_seconds < 1:
        task.status = "processing"
        db.add(task)
        db.commit()
        db.refresh(task)
        return

    prompt_text = (task.prompt or "").lower()
    if "fail" in prompt_text:
        task.status = "failed"
        task.error_message = "mock generation failed"
        task.finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
    else:
        task.status = "success"
        task.result_url = f"https://mock-assets.local/pet/generated-{task.id}.png"
        task.finished_at = datetime.now(timezone.utc).replace(tzinfo=None)

    db.add(task)
    db.commit()
    db.refresh(task)


def get_generate_result(task_id: int, current_user: User, db: Session) -> PetGenerateResultData:
    stmt = (
        select(PetGenerateTask)
        .join(Pet, Pet.id == PetGenerateTask.pet_id)
        .where(PetGenerateTask.id == task_id, Pet.user_id == current_user.id)
    )
    task = db.scalar(stmt)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Generate task not found.")

    _advance_task_state(task, db)
    return PetGenerateResultData(
        taskId=task.id,
        status=task.status,
        previewImageUrl=MOCK_PREVIEW_IMAGE_URL,
        generatedImageUrl=task.result_url,
    )


def create_pet_from_task(payload: PetCreateRequest, current_user: User, db: Session) -> PetCreateData:
    stmt = (
        select(PetGenerateTask)
        .join(Pet, Pet.id == PetGenerateTask.pet_id)
        .where(PetGenerateTask.id == payload.task_id, Pet.user_id == current_user.id)
    )
    task = db.scalar(stmt)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Generate task not found.")
    if task.status != "success":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Generate task is not successful yet.",
        )

    pet = Pet(
        user_id=current_user.id,
        name=payload.pet_name.strip(),
        species=_normalize_pet_type(payload.pet_type),
    )
    db.add(pet)
    db.commit()
    db.refresh(pet)

    task.pet_id = pet.id
    db.add(task)
    db.commit()

    return PetCreateData(
        petId=pet.id,
        petName=pet.name,
        petType=pet.species,
        generatedImageUrl=task.result_url,
    )
