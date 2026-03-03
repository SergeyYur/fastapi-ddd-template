import uvicorn

from infrastructure.config import get_settings

settings = get_settings()


if __name__ == "__main__":
    uvicorn.run(
        app="presentation.api:create_app",
        factory=True,
        reload=settings.app.debug,
        host=settings.uvicorn.host,
        port=settings.uvicorn.port,
        workers=None if settings.app.debug else settings.uvicorn.workers,
        log_config=None,
    )
