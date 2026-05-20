from fastapi import APIRouter

from app.core.response import ok

router = APIRouter()


@router.get("/health")
def health_check() -> dict:
    return ok(data={"service": "pet-ai-backend", "status": "healthy"})

