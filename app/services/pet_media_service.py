from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pet import Pet
from app.models.pet_media import PetMedia
from app.models.user import User
from app.schemas.pet_media import PetUploadData, PetValidateData, PetValidateRequest
from app.services.storage_service import media_url_to_local_path, save_upload_file
from app.services.vision_mock_service import analyze_media

ALLOWED_IMAGE_SUFFIX = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_VIDEO_SUFFIX = {".mp4", ".mov", ".avi", ".mkv"}


def _detect_media_type(file: UploadFile) -> str:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix in ALLOWED_IMAGE_SUFFIX:
        return "image"
    if suffix in ALLOWED_VIDEO_SUFFIX:
        return "video"
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only image/video files are supported.")


def _ensure_pet_for_user(user: User, db: Session) -> Pet:
    pet = db.scalar(select(Pet).where(Pet.user_id == user.id).order_by(Pet.id.asc()))
    if pet:
        return pet

    pet = Pet(user_id=user.id, name="My Pet", species="cat")
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


def upload_pet_media(file: UploadFile, current_user: User, db: Session) -> PetUploadData:
    media_type = _detect_media_type(file)
    pet = _ensure_pet_for_user(current_user, db)
    stored_file = save_upload_file(file, media_type)

    media = PetMedia(
        pet_id=pet.id,
        media_type=media_type,
        media_url=stored_file.media_url,
        source="upload",
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    return PetUploadData(mediaId=media.id, mediaType=media.media_type, mediaUrl=media.media_url)


def validate_pet_media(payload: PetValidateRequest, current_user: User, db: Session) -> PetValidateData:
    stmt = (
        select(PetMedia)
        .join(Pet, Pet.id == PetMedia.pet_id)
        .where(PetMedia.id == payload.media_id, Pet.user_id == current_user.id)
    )
    media = db.scalar(stmt)
    if media is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media not found.")

    try:
        local_path = media_url_to_local_path(media.media_url)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid media path.") from exc

    if not local_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media file not found.")

    result = analyze_media(local_path, media.media_type)
    return PetValidateData(mediaId=media.id, **result)
