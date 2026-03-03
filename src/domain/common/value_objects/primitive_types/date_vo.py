from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from datetime import date
from datetime import datetime
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class DateTypeError(ValidationError):
    message: str = "Input should be a valid date"


@dataclass(frozen=True)
class DateVO(GenericValueObject[date | None], ABC):
    value: date | None = field(default=None)

    none_allowed: ClassVar[bool] = True

    error_date_type: ClassVar[type[DateTypeError]] = DateTypeError

    def __init_subclass__(
            cls,
            *,
            none_allowed: bool | None = True,
            error_date_type: type[DateTypeError] = DateTypeError,
    ) -> None:
        super().__init_subclass__()

        cls.none_allowed = none_allowed
        cls.error_date_type = error_date_type

    def __validate__(self) -> None:
        if self.value is None:
            if not self.none_allowed:
                raise self.error_date_type(
                    context={"type": "date_type", "value": self.value}
                )

            return

        if isinstance(self.value, datetime) or not isinstance(self.value, date):
            raise self.error_date_type(
                context={"type": "date_type", "value": self.value}
            )
