from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.core.config import ROOT_DIR

router = APIRouter(tags=["admin"])


@router.get("/admin/progress")
def progress_dashboard() -> FileResponse:
    page_path = ROOT_DIR / "app" / "static" / "admin" / "progress.html"
    return FileResponse(path=str(page_path))
