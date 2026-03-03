from abc import ABC
from abc import abstractmethod

from domain.common.entities import BaseEntity
from infrastructure.database.models import BaseModel


class BaseMapper(ABC):

    @abstractmethod
    def model_to_entity(self, model: BaseModel) -> BaseEntity:
        raise NotImplementedError

    @abstractmethod
    def entity_to_model(self, entity: BaseEntity) -> BaseModel:
        raise NotImplementedError
