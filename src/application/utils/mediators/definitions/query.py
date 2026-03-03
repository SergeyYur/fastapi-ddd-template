from dataclasses import dataclass
from dataclasses import field
from typing import Any

from application.common.queries import BaseQuery
from application.common.queries import BaseQueryHandler
from application.utils.mediators.base import BaseMediator
from domain.common.exceptions import BaseError


@dataclass
class QueryHandlerNotRegisteredError(BaseError):
    code: int = 500
    message: str = "Not registered query handler for {query_type}"


@dataclass(eq=False)
class QueryMediator(BaseMediator):
    _handlers: dict[type[BaseQuery], type[BaseQueryHandler[Any, Any]]] = field(init=False, repr=False, default_factory=dict)

    def register_handler(self, *, query_type: type[BaseQuery], handler_type: type[BaseQueryHandler[Any, Any]]) -> None:
        self._handlers[query_type] = handler_type

    async def query(self, *, query: BaseQuery) -> Any:
        handler_type = self._handlers.get(type(query), None)
        if not handler_type:
            raise QueryHandlerNotRegisteredError(context={"query_type": type(query)})

        handler: BaseQueryHandler[Any, Any] = await self.container.get(handler_type)

        return await handler.handle(query)
