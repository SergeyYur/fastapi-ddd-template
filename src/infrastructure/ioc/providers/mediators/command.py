from dishka import AsyncContainer
from dishka import Provider
from dishka import Scope
from dishka import provide

from application.utils.mediators import CommandMediator


class CommandMediatorProvider(Provider):

    @provide(scope=Scope.APP)
    async def get_command_mediator(self, container: AsyncContainer) -> CommandMediator:
        command_mediator = CommandMediator(container=container)

        return command_mediator
