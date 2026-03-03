from dataclasses import dataclass

from application.common.events import BaseEventHandler
from application.common.events import BaseIntegrationEvent
from application.common.interfaces import EventBus
from domain.common.events import BaseEvent
from infrastructure.log import get_logger
from infrastructure.messaging.event_bus.event_registry import EventTransformerNotRegisteredError

log = get_logger(__name__)


@dataclass
class IntegrationEventHandlerPublisher(BaseEventHandler[BaseEvent, None]):
    event_bus: EventBus

    async def handle(self, event: BaseEvent) -> None:
        try:
            integration_event: BaseIntegrationEvent = await self.event_bus.transform(event)
        except EventTransformerNotRegisteredError:
            log.debug(
                event="No transformer registered for event, skipping integration event publishing",
                event_type=type(event).__name__,
            )
            return

        await self.event_bus.publish(integration_event)
        log.info(
            event="Integration event published",
            domain_event_type=type(event).__name__,
            integration_event_type=type(integration_event).__name__,
        )
