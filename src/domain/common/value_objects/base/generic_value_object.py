from abc import ABC
from dataclasses import dataclass
from typing import Any
from typing import Generic
from typing import TypeVar

from domain.common.value_objects.base.base_value_object import BaseValueObject

VT = TypeVar("VT", bound=Any)


@dataclass(frozen=True)
class GenericValueObject(BaseValueObject, Generic[VT], ABC):
    value: VT

    def as_generic_type(self) -> VT:
        return self.value
