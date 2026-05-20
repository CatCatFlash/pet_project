from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from app.core.config import ROOT_DIR

_PROGRESS_FILE = ROOT_DIR / "storage" / "progress" / "conversation_progress.json"

_EDITABLE_FIELDS = [
    "agentId",
    "windowName",
    "owner",
    "milestone",
    "status",
    "progress",
    "blocker",
    "nextAction",
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _default_data() -> dict[str, Any]:
    return {
        "meta": {
            "version": 3,
            "updatedAt": _now_iso(),
        },
        "items": [],
        "archives": [],
    }


def _ensure_file() -> None:
    _PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not _PROGRESS_FILE.exists():
        _PROGRESS_FILE.write_text(
            json.dumps(_default_data(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def _normalize_data(data: dict[str, Any]) -> dict[str, Any]:
    normalized = _default_data()
    if isinstance(data.get("meta"), dict):
        normalized["meta"].update(data["meta"])
    if isinstance(data.get("items"), list):
        normalized["items"] = data["items"]
    if isinstance(data.get("archives"), list):
        normalized["archives"] = data["archives"]
    return normalized


def _write_raw(data: dict[str, Any]) -> dict[str, Any]:
    data["meta"]["updatedAt"] = _now_iso()
    _PROGRESS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def read_board() -> dict[str, Any]:
    _ensure_file()
    data = json.loads(_PROGRESS_FILE.read_text(encoding="utf-8-sig"))
    normalized = _normalize_data(data)
    if normalized != data:
        _write_raw(normalized)
    return normalized


def write_board(data: dict[str, Any]) -> dict[str, Any]:
    return _write_raw(_normalize_data(data))


def _build_item(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(uuid4()),
        "agentId": payload.get("agentId", ""),
        "windowName": payload.get("windowName", "Untitled Window"),
        "owner": payload.get("owner", "Unassigned"),
        "milestone": payload.get("milestone", "Undefined"),
        "status": payload.get("status", "todo"),
        "progress": int(payload.get("progress", 0)),
        "blocker": payload.get("blocker", ""),
        "nextAction": payload.get("nextAction", ""),
        "updatedAt": _now_iso(),
    }


def create_item(payload: dict[str, Any]) -> dict[str, Any]:
    data = read_board()
    item = _build_item(payload)
    data["items"].append(item)
    write_board(data)
    return item


def update_item(item_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    data = read_board()
    for item in data["items"]:
        if item.get("id") == item_id:
            _apply_payload(item, payload)
            item["updatedAt"] = _now_iso()
            write_board(data)
            return item
    return None


def upsert_item_by_agent(agent_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    data = read_board()
    for item in data["items"]:
        if item.get("agentId") == agent_id:
            _apply_payload(item, payload)
            item["agentId"] = agent_id
            item["updatedAt"] = _now_iso()
            write_board(data)
            return item

    item_payload = dict(payload)
    item_payload["agentId"] = agent_id
    item = _build_item(item_payload)
    data["items"].append(item)
    write_board(data)
    return item


def _apply_payload(item: dict[str, Any], payload: dict[str, Any]) -> None:
    for field in _EDITABLE_FIELDS:
        if field in payload:
            item[field] = int(payload[field]) if field == "progress" else payload[field]


def delete_item(item_id: str) -> bool:
    data = read_board()
    before = len(data["items"])
    data["items"] = [item for item in data["items"] if item.get("id") != item_id]
    if len(data["items"]) == before:
        return False
    write_board(data)
    return True


def create_archive(summary: dict[str, Any]) -> dict[str, Any]:
    data = read_board()
    archive = {
        "id": str(uuid4()),
        "title": summary.get("title", "Iteration Archive"),
        "summary": summary.get("summary", ""),
        "completed": summary.get("completed", []),
        "risks": summary.get("risks", []),
        "nextFocus": summary.get("nextFocus", []),
        "snapshotAt": _now_iso(),
        "boardSnapshot": data["items"],
    }
    data["archives"].insert(0, archive)
    write_board(data)
    return archive


def list_archives() -> list[dict[str, Any]]:
    return read_board()["archives"]
