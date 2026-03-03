from dishka import AsyncContainer
from dishka import Provider
from dishka import make_async_container

from infrastructure.ioc.providers import CommandMediatorProvider
from infrastructure.ioc.providers import DatabaseProvider
from infrastructure.ioc.providers import EventBusProvider
from infrastructure.ioc.providers import EventMediatorProvider
from infrastructure.ioc.providers import MessageBrokerProvider
from infrastructure.ioc.providers import QueryMediatorProvider
from infrastructure.ioc.providers import SettingsProvider

LIST_PROVIDERS: list[Provider] = [
    DatabaseProvider(),
    CommandMediatorProvider(),
    EventMediatorProvider(),
    QueryMediatorProvider(),
    EventBusProvider(),
    MessageBrokerProvider(),
    SettingsProvider(),
]

container: AsyncContainer = make_async_container(*LIST_PROVIDERS)
