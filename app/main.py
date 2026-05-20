import logging

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.core.config import settings
from app.core.response import fail
from app.services.storage_service import _media_root

logger = logging.getLogger(__name__)


class UTF8JSONResponse(JSONResponse):
    media_type = "application/json; charset=utf-8"


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.APP_DEBUG,
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException) -> UTF8JSONResponse:
        return UTF8JSONResponse(
            status_code=exc.status_code,
            content=fail(code=exc.status_code, message=str(exc.detail)),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError) -> UTF8JSONResponse:
        return UTF8JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=fail(
                code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                message="Invalid request parameters",
                data={"errors": exc.errors()},
            ),
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(_: Request, exc: Exception) -> UTF8JSONResponse:
        logger.exception("Unhandled exception: %s", exc)
        return UTF8JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=fail(code=status.HTTP_500_INTERNAL_SERVER_ERROR, message="Internal server error"),
        )

    app.mount(settings.MEDIA_URL_PREFIX, StaticFiles(directory=str(_media_root())), name="media")
    app.include_router(api_v1_router, prefix="/api/v1")
    return app


app = create_app()
