from abc import ABC
from abc import abstractmethod
from typing import Generic
from typing import TypeVar
from uuid import UUID

from domain.common.entities import BaseEntity

T = TypeVar("T", bound=BaseEntity)

class BaseRepository(ABC, Generic[T]):

    @abstractmethod
    async def select_by_guid(self, guid: UUID) -> T:
        raise NotImplementedError

    @abstractmethod
    async def create(self, entity: T) -> None:
        raise NotImplementedError

    @abstractmethod
    async def update(self, entity: T) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete_by_guid(self, guid: UUID) -> None:
        raise NotImplementedError
