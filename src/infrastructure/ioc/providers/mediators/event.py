from dishka import AsyncContainer
from dishka import Provider
from dishka import Scope
from dishka import provide

from application.utils.mediators import EventMediator
from domain.common.events import BaseEvent
from infrastructure.messaging.event_bus.event_handler import IntegrationEventHandlerPublisher


class EventMediatorProvider(Provider):
    integration_event_handler = provide(IntegrationEventHandlerPublisher, scope=Scope.REQUEST)

    @provide(scope=Scope.APP)
    async def get_event_mediator(
            self,
            container: AsyncContainer,
    ) -> EventMediator:
        event_mediator = EventMediator(container=container)

        event_mediator.register_handlers(
            event_type=BaseEvent,
            handler_types=[IntegrationEventHandlerPublisher]
        )
        return event_mediator
