from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pet import Pet
from app.models.pet_generate_task import PetGenerateTask
from app.models.user import User
from app.schemas.pet_home import PetHomeData
from app.services.pet_state_service import build_pet_home_data


def _get_pet_for_user(user_id: int, db: Session, pet_id: int | None = None) -> Pet:
    if pet_id is not None:
        pet = db.scalar(select(Pet).where(Pet.id == pet_id, Pet.user_id == user_id))
        if pet is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet not found.")
        return pet

    pet = db.scalar(select(Pet).where(Pet.user_id == user_id).order_by(Pet.id.desc()))
    if pet is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Current user has no pet.")
    return pet


def _get_generated_image_url(pet_id: int, db: Session) -> str | None:
    task = db.scalar(
        select(PetGenerateTask)
        .where(PetGenerateTask.pet_id == pet_id, PetGenerateTask.status == "success")
        .order_by(PetGenerateTask.id.desc())
    )
    return task.result_url if task else None


def get_pet_detail_data(current_user: User, db: Session, pet_id: int | None = None) -> PetHomeData:
    pet = _get_pet_for_user(current_user.id, db, pet_id)
    generated_url = _get_generated_image_url(pet.id, db)
    return build_pet_home_data(pet, generated_url)


def get_pet_state_data(current_user: User, db: Session, pet_id: int | None = None) -> PetHomeData:
    pet = _get_pet_for_user(current_user.id, db, pet_id)
    generated_url = _get_generated_image_url(pet.id, db)
    return build_pet_home_data(pet, generated_url)
