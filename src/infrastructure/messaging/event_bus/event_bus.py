from dataclasses import dataclass
from dataclasses import field
from typing import Any
from typing import Type

from application.common.events import BaseIntegrationEvent
from domain.common.events import BaseEvent
from infrastructure.log import get_logger
from infrastructure.messaging.broker import KafkaMessage
from infrastructure.messaging.broker import KafkaMessageBroker
from infrastructure.messaging.event_bus.event_registry import IntegrationEventRegistry
from infrastructure.messaging.event_bus.handlers import BaseHandler
from infrastructure.messaging.event_bus.transformers import BaseTransformer
from infrastructure.messaging.topics import INTEGRATION_EVENT_TOPIC

log = get_logger(__name__)


@dataclass
class KafkaEventBus:
    container: Any = field(repr=False)

    message_broker: KafkaMessageBroker = field(repr=False)
    integration_event_registry: IntegrationEventRegistry = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.integration_event_registry = IntegrationEventRegistry(container=self.container)

    # ==================== Facade Methods for Registry ====================
    # These methods delegate to IntegrationEventRegistry, providing a single
    # interface for all integration event operations.

    def register_transformer(self, event: Type[BaseEvent], transformer: Type[BaseTransformer]) -> None:
        self.integration_event_registry.register_transformer(event, transformer)

    def register_handlers(self, integration_event: Type[BaseIntegrationEvent], handlers: list[Type[BaseHandler]]) -> None:
        self.integration_event_registry.register_handlers(integration_event, handlers)

    async def transform(self, event: BaseEvent) -> BaseIntegrationEvent:
        return await self.integration_event_registry.transform(event)

    async def handle(self, integration_event: BaseIntegrationEvent) -> None:
        return await self.integration_event_registry.handle(integration_event)

    # ==================== Core EventBus Methods ====================

    async def process(self, integration_event: BaseIntegrationEvent) -> None:
        await self.integration_event_registry.handle(integration_event)
        log.info(
            event="Integration event processed",
            event_type=type(integration_event).__name__,
        )

    async def publish(self, integration_event: BaseIntegrationEvent) -> None:
        await self.message_broker.publish_message(
            message=KafkaMessage(
                type="event",
                data=integration_event.to_dict(),
                metadata={
                    "class_name": integration_event.__class__.__qualname__,
                    "class_path": integration_event.__module__,
                }
            ),
            topic=INTEGRATION_EVENT_TOPIC
        )
        log.info(
            event="Integration event published to Kafka",
            event_id=integration_event.event_guid,
            event_type=type(integration_event).__name__,
        )
