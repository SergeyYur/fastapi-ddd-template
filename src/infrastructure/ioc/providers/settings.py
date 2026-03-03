from dishka import Provider
from dishka import Scope
from dishka import provide

from infrastructure.config import Settings
from infrastructure.config import get_settings


class SettingsProvider(Provider):

    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        return get_settings()
