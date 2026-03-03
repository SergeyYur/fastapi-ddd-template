from dataclasses import dataclass
from dataclasses import field
from typing import Any

from application.common.commands import BaseCommand
from application.common.commands import BaseCommandHandler
from application.utils.mediators.base import BaseMediator
from domain.common.exceptions import BaseError


@dataclass
class CommandHandlerNotRegisteredError(BaseError):
    code: int = 500
    message: str = "Not registered command handler for {command_type}"


@dataclass(eq=False)
class CommandMediator(BaseMediator):
    _handlers: dict[type[BaseCommand], type[BaseCommandHandler[Any, Any]]] = field(init=False, repr=False, default_factory=dict)

    def register_handler(self, *, command_type: type[BaseCommand], handler_type: type[BaseCommandHandler[Any, Any]]) -> None:
        self._handlers[command_type] = handler_type

    async def send(self, *, command: BaseCommand) -> Any:
        handler_type = self._handlers.get(type(command), None)
        if not handler_type:
            raise CommandHandlerNotRegisteredError(context={"command_type": type(command)})

        handler: BaseCommandHandler[Any, Any] = await self.container.get(handler_type)

        return await handler.handle(command)
