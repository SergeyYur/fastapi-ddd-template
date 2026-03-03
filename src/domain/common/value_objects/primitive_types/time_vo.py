from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from datetime import time
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class TimeTypeError(ValidationError):
    message: str = "Input should be a valid time"


@dataclass(frozen=True)
class TimeVO(GenericValueObject[time | None], ABC):
    value: time | None = field(default=None)

    none_allowed: ClassVar[bool] = True

    error_time_type: ClassVar[type[TimeTypeError]] = TimeTypeError

    def __init_subclass__(
            cls,
            *,
            none_allowed: bool | None = True,
            error_time_type: type[TimeTypeError] = TimeTypeError,
    ) -> None:
        super().__init_subclass__()

        cls.none_allowed = none_allowed
        cls.error_time_type = error_time_type

    def __validate__(self) -> None:
        if self.value is None:
            if not self.none_allowed:
                raise self.error_time_type(context={"type": "time_type", "value": self.value})

            return

        if not isinstance(self.value, time):
            raise self.error_time_type(context={"type": "time_type", "value": self.value})
