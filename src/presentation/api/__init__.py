from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dishka import FromDishka
from dishka.integrations import fastapi as fastapi_integration
from dishka.integrations import faststream as faststream_integration
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from faststream.kafka import KafkaBroker
from faststream.kafka import KafkaRouter
from prometheus_fastapi_instrumentator import Instrumentator

from infrastructure.config import get_settings
from infrastructure.ioc import container
from infrastructure.log import get_logger
from infrastructure.log import setup_logging
from infrastructure.messaging.broker import KafkaMessage
from infrastructure.messaging.broker.kafka_message_consumer import KafkaMessageConsumer
from infrastructure.messaging.topics import INTEGRATION_EVENT_TOPIC
from presentation.api.rest import rest_api

log = get_logger(__name__)
settings = get_settings()


def setup_kafka_router(app: FastAPI, kafka_broker: KafkaBroker) -> None:
    kafka_router: KafkaRouter = KafkaRouter()

    @kafka_router.subscriber(INTEGRATION_EVENT_TOPIC)
    @faststream_integration.inject
    async def integration_event_handler(message: KafkaMessage, message_consumer: FromDishka[KafkaMessageConsumer]) -> None:
        log.info(event="Message receive", message=message)
        await message_consumer.process(message)

    kafka_broker.include_router(kafka_router)

    faststream_integration.setup_dishka(
        container=app.state.dishka_container,
        broker=kafka_broker
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    kafka_broker: KafkaBroker = await app.state.dishka_container.get(KafkaBroker)
    setup_kafka_router(app, kafka_broker)
    await kafka_broker.start()
    try:
        yield
    finally:
        await kafka_broker.stop()


def create_app() -> FastAPI:
    setup_logging(settings=settings)

    app: FastAPI = FastAPI(
        title=settings.app.name,
        version=settings.app.version,
        debug=settings.app.debug,
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
        default_response_class=ORJSONResponse,
    )

    app.add_middleware(
        middleware_class=CORSMiddleware,
        allow_origins=settings.app.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.mount(path="/api/", app=rest_api)

    @app.get(path="/health", tags=["health"])
    async def health_check() -> dict[str, str]:
        return {
            "name": settings.app.name,
            "version": settings.app.version,
            "status": "healthy",
        }

    Instrumentator().instrument(app).expose(app, tags=["metrics"])

    fastapi_integration.setup_dishka(container=container, app=app)

    return app
