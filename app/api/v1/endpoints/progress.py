from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.admin.progress_store import (
    create_archive,
    create_item,
    delete_item,
    list_archives,
    read_board,
    update_item,
    upsert_item_by_agent,
)
from app.core.response import UTF8JSONResponse, ok

router = APIRouter(prefix="/progress", tags=["progress"], default_response_class=UTF8JSONResponse)

_ALLOWED_STATUS = {"todo", "in_progress", "blocked", "done"}


class ProgressPayload(BaseModel):
    agentId: str = Field(default="", max_length=80)
    windowName: str = Field(min_length=1, max_length=80)
    owner: str = Field(default="Unassigned", max_length=40)
    milestone: str = Field(default="Undefined", max_length=120)
    status: str = Field(default="todo")
    progress: int = Field(default=0, ge=0, le=100)
    blocker: str = Field(default="", max_length=500)
    nextAction: str = Field(default="", max_length=500)


class ProgressUpdatePayload(BaseModel):
    agentId: str | None = Field(default=None, max_length=80)
    windowName: str | None = Field(default=None, min_length=1, max_length=80)
    owner: str | None = Field(default=None, max_length=40)
    milestone: str | None = Field(default=None, max_length=120)
    status: str | None = Field(default=None)
    progress: int | None = Field(default=None, ge=0, le=100)
    blocker: str | None = Field(default=None, max_length=500)
    nextAction: str | None = Field(default=None, max_length=500)


class ProgressReportPayload(BaseModel):
    agentId: str = Field(min_length=1, max_length=80)
    windowName: str = Field(min_length=1, max_length=80)
    owner: str = Field(default="Unassigned", max_length=40)
    milestone: str = Field(default="Undefined", max_length=120)
    status: str = Field(default="todo")
    progress: int = Field(default=0, ge=0, le=100)
    blocker: str = Field(default="", max_length=500)
    nextAction: str = Field(default="", max_length=500)


class ArchivePayload(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    summary: str = Field(default="", max_length=1000)
    completed: list[str] = Field(default_factory=list, max_length=20)
    risks: list[str] = Field(default_factory=list, max_length=20)
    nextFocus: list[str] = Field(default_factory=list, max_length=20)


def _validate_status(data: dict[str, Any]) -> None:
    status_value = data.get("status")
    if status_value is not None and status_value not in _ALLOWED_STATUS:
        raise HTTPException(status_code=400, detail="status must be one of: todo, in_progress, blocked, done")


@router.get("")
def get_progress_board() -> dict:
    return ok(data=read_board())


@router.get("/archives")
def get_progress_archives() -> dict:
    return ok(data={"items": list_archives()})


@router.post("")
def create_progress_item(payload: ProgressPayload) -> dict:
    data = payload.model_dump()
    _validate_status(data)
    return ok(data=create_item(data), message="created")


@router.post("/report")
def report_progress(payload: ProgressReportPayload) -> dict:
    data = payload.model_dump()
    _validate_status(data)
    item = upsert_item_by_agent(agent_id=data["agentId"], payload=data)
    return ok(data=item, message="reported")


@router.post("/archives")
def archive_progress_snapshot(payload: ArchivePayload) -> dict:
    return ok(data=create_archive(payload.model_dump()), message="archived")


@router.put("/{item_id}")
def update_progress_item(item_id: str, payload: ProgressUpdatePayload) -> dict:
    data = payload.model_dump(exclude_none=True)
    _validate_status(data)
    item = update_item(item_id, data)
    if item is None:
        raise HTTPException(status_code=404, detail="progress item not found")
    return ok(data=item, message="updated")


@router.delete("/{item_id}")
def delete_progress_item(item_id: str) -> dict:
    success = delete_item(item_id)
    if not success:
        raise HTTPException(status_code=404, detail="progress item not found")
    return ok(message="deleted")
