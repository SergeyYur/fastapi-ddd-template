from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from typing import Generic
from typing import TypeVar

from application.common.events import BaseIntegrationEvent
from domain.common.events import BaseEvent


ET = TypeVar("ET", bound=BaseEvent)
IET = TypeVar("IET", bound=BaseIntegrationEvent)


@dataclass
class BaseTransformer(ABC, Generic[ET, IET]):

    @abstractmethod
    async def transform(self, event: ET) -> IET:
        raise NotImplementedError
