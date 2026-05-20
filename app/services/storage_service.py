from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import settings


@dataclass
class StoredFile:
    media_url: str
    local_path: str
    size: int


def _media_root() -> Path:
    root = Path(settings.MEDIA_ROOT)
    root.mkdir(parents=True, exist_ok=True)
    return root


def save_upload_file(file: UploadFile, media_type: str) -> StoredFile:
    suffix = Path(file.filename or "").suffix.lower()
    date_folder = datetime.utcnow().strftime("%Y%m%d")
    target_dir = _media_root() / media_type / date_folder
    target_dir.mkdir(parents=True, exist_ok=True)

    target_name = f"{uuid4().hex}{suffix}"
    target_path = target_dir / target_name

    with target_path.open("wb") as output:
        output.write(file.file.read())

    relative_path = target_path.relative_to(_media_root()).as_posix()
    media_url = f"{settings.MEDIA_URL_PREFIX}/{relative_path}"
    return StoredFile(media_url=media_url, local_path=str(target_path), size=target_path.stat().st_size)


def media_url_to_local_path(media_url: str) -> Path:
    prefix = settings.MEDIA_URL_PREFIX.rstrip("/")
    if not media_url.startswith(prefix + "/"):
        raise ValueError("media_url 非本地存储路径")
    relative = media_url[len(prefix) + 1 :]
    return _media_root() / relative

