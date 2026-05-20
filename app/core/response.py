from typing import Any

from fastapi.responses import JSONResponse


def ok(data: Any = None, message: str = "success") -> dict[str, Any]:
    return {
        "code": 0,
        "message": message,
        "data": data if data is not None else {},
    }


def fail(code: int = 1, message: str = "error", data: Any = None) -> dict[str, Any]:
    return {
        "code": code,
        "message": message,
        "data": data if data is not None else {},
    }


class UTF8JSONResponse(JSONResponse):
    media_type = "application/json; charset=utf-8"
