from dishka import AnyOf
from dishka import AsyncContainer
from dishka import Provider
from dishka import Scope
from dishka import provide

from application.common.interfaces import EventBus
from infrastructure.messaging.broker import KafkaMessageBroker
from infrastructure.messaging.event_bus import KafkaEventBus
from infrastructure.messaging.event_bus.event_registry import IntegrationEventRegistry


class EventBusProvider(Provider):

    @provide(scope=Scope.APP)
    def get_event_bus(
            self,
            container: AsyncContainer,
            message_broker: KafkaMessageBroker,
    ) -> AnyOf[EventBus, KafkaEventBus]:
        event_bus = KafkaEventBus(container=container, message_broker=message_broker)

        return event_bus  # type: ignore[return-value]
