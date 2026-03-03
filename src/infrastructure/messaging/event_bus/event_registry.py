from asyncio import gather
from collections import defaultdict
from dataclasses import dataclass
from dataclasses import field
from typing import Any
from typing import Generic

from application.common.events import BaseIntegrationEvent
from domain.common.events import BaseEvent
from domain.common.exceptions import BaseError
from infrastructure.messaging.event_bus.handlers import BaseHandler
from infrastructure.messaging.event_bus.transformers import ET
from infrastructure.messaging.event_bus.transformers import IET
from infrastructure.messaging.event_bus.transformers import BaseTransformer


@dataclass
class EventTransformerNotRegisteredError(BaseError):
    code: int = 500
    message: str = "Not registered event transformer for {event_type}"


@dataclass
class IntegrationEventRegistry(Generic[ET, IET]):
    container: Any = field(repr=False)

    _transformers: dict[type[ET], type[BaseTransformer]] = field(default_factory=dict)
    _handlers: defaultdict[type[IET], list[type[BaseHandler]]] = field(default_factory=lambda: defaultdict(list))

    def register_transformer(self, event: type[ET], transformer: type[BaseTransformer]) -> None:
        self._transformers[event] = transformer

    def register_handlers(self, integration_event: type[IET], handlers: list[type[BaseHandler]]) -> None:
        self._handlers[integration_event].extend(handlers)

    async def transform(self, event: BaseEvent) -> BaseIntegrationEvent:
        if type(event) not in self._transformers.keys():
            raise EventTransformerNotRegisteredError(context={"event_type": type(event)})

        transformer_type: type[BaseTransformer] = self._transformers[type(event)]
        transformer: BaseTransformer = await self.container.get(transformer_type)

        return await transformer.transform(event)

    async def handle(self, integration_event: BaseIntegrationEvent | list[BaseIntegrationEvent]) -> None:
        if isinstance(integration_event, BaseIntegrationEvent):
            integration_event = [integration_event]

        for event in integration_event:
            handler_types: list[type[BaseHandler]] = []

            for type_, types in self._handlers.items():
                if isinstance(event, type_):
                    handler_types.extend(types)

            handlers = [await self.container.get(ht) for ht in handler_types]
            await gather(*[handler.handle(event) for handler in handlers])
