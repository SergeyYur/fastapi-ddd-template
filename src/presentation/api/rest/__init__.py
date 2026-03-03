from fastapi import FastAPI

from infrastructure.config import get_settings
from presentation.api.rest.middlewares import ErrorHandlerMiddleware
from presentation.api.rest.routers.v1 import v1_api_router

settings = get_settings()

rest_api: FastAPI = FastAPI(
    title=f"{settings.app.name} - REST API",
    version=settings.app.version,
    debug=settings.app.debug,
)
rest_api.add_middleware(ErrorHandlerMiddleware)
rest_api.include_router(prefix="/v1", router=v1_api_router)
