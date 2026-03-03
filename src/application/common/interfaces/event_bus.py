from typing import Protocol

from application.common.events import BaseIntegrationEvent
from domain.common.events import BaseEvent


class EventBus(Protocol):

    async def transform(self, event: BaseEvent) -> BaseIntegrationEvent:
        ...

    async def publish(self, integration_event: BaseIntegrationEvent) -> None:
        ...
