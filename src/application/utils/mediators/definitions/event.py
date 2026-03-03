from asyncio import gather
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from dataclasses import field
from typing import Any

from application.common.events import BaseEventHandler
from application.utils.mediators.base import BaseMediator
from domain.common.events import BaseEvent


@dataclass(eq=False)
class EventMediator(BaseMediator):
    _handlers: defaultdict[type[BaseEvent], list[type[BaseEventHandler[Any, Any]]]] = field(
        init=False,
        repr=False,
        default_factory=lambda: defaultdict(list)
    )

    def register_handlers(self, *, event_type: type[BaseEvent], handler_types: list[type[BaseEventHandler[Any, Any]]]) -> None:
        self._handlers[event_type].extend(handler_types)

    async def publish(self, *, events: BaseEvent | Sequence[BaseEvent]) -> list[Any]:
        results: list[Any] = []

        if not isinstance(events, Sequence):
            events = [events]

        for event in events:
            handlers: list[BaseEventHandler[Any, Any]] = []

            for type_, handler_types in self._handlers.items():
                if isinstance(event, type_):
                    for handler_type in handler_types:
                        handler = await self.container.get(handler_type)
                        handlers.append(handler)

            results.extend(await gather(*[handler.handle(event) for handler in handlers]))

        return results
