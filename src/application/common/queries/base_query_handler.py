from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any
from typing import Generic
from typing import TypeVar

from application.common.queries.base_query import BaseQuery

QT = TypeVar("QT", bound=BaseQuery)
QR = TypeVar("QR", bound=Any)


@dataclass
class BaseQueryHandler(ABC, Generic[QT, QR]):

    @abstractmethod
    async def handle(self, query: QT) -> QR:
        pass
