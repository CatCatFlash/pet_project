from fastapi import APIRouter

from app.api.v1.endpoints.admin import router as admin_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.auth import session_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.pet import router as pet_router
from app.api.v1.endpoints.progress import router as progress_router
from app.api.v1.endpoints.user import router as user_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router, tags=["health"])
api_v1_router.include_router(auth_router)
api_v1_router.include_router(session_router)
api_v1_router.include_router(pet_router)
api_v1_router.include_router(user_router)
api_v1_router.include_router(progress_router)
api_v1_router.include_router(admin_router)
