from collections.abc import Awaitable
from collections.abc import Callable

from fastapi.requests import Request
from fastapi.responses import ORJSONResponse
from fastapi.responses import Response
from starlette.middleware.base import BaseHTTPMiddleware

from domain.common.exceptions import BaseError
from infrastructure.config import get_settings
from infrastructure.log import get_logger

log = get_logger(__name__)
settings = get_settings()


class ErrorHandlerMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        try:
            return await call_next(request)
        except BaseError as error:
            return ORJSONResponse(
                status_code=error.code,
                content={"message": error.message, "context": error.context}
            )
        except Exception as error:
            if settings.app.debug:
                return ORJSONResponse(status_code=500, content={"message": str(error)})

            log.error(f"Internal error: {error}")
            return ORJSONResponse(status_code=500, content={"message": "Internal error."})
