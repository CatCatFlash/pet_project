from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import ok
from app.core.security import get_current_user
from app.models.user import User
from app.services.auth_service import get_profile_data

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/profile")
def profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    data = get_profile_data(current_user, db)
    return ok(data=data.model_dump(by_alias=True))
