from dishka import AsyncContainer
from dishka import Provider
from dishka import Scope
from dishka import provide

from application.utils.mediators import QueryMediator


class QueryMediatorProvider(Provider):

    @provide(scope=Scope.APP)
    async def get_query_mediator(self, container: AsyncContainer) -> QueryMediator:
        query_mediator = QueryMediator(container=container)

        return query_mediator
