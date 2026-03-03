from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from datetime import datetime
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class DateTimeTypeError(ValidationError):
    message: str = "Input should be a valid datetime"


@dataclass(frozen=True)
class DateTimeVO(GenericValueObject[datetime | None], ABC):
    value: datetime | None = field(default=None)

    none_allowed: ClassVar[bool] = True

    error_datetime_type: ClassVar[type[DateTimeTypeError]] = DateTimeTypeError

    def __init_subclass__(
            cls,
            *,
            none_allowed: bool | None = True,
            error_datetime_type: type[DateTimeTypeError] = DateTimeTypeError,
    ) -> None:
        super().__init_subclass__()

        cls.none_allowed = none_allowed
        cls.error_datetime_type = error_datetime_type

    def __validate__(self) -> None:
        if self.value is None:
            if not self.none_allowed:
                raise self.error_datetime_type(
                    context={"type": "datetime_type", "value": self.value}
                )

            return

        if not isinstance(self.value, datetime):
            raise self.error_datetime_type(
                context={"type": "datetime_type", "value": self.value}
            )
