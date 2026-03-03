from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from typing import Generic
from typing import TypeVar

from application.common.events import BaseIntegrationEvent

IET = TypeVar("IET", bound=BaseIntegrationEvent)


@dataclass
class BaseHandler(ABC, Generic[IET]):

    @abstractmethod
    async def handle(self, integration_event: IET) -> None:
        pass
