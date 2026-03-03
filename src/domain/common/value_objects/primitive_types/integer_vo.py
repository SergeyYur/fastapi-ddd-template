from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class IntegerTypeError(ValidationError):
    message: str = "Input should be a valid integer"


@dataclass(frozen=True)
class IntegerVO(GenericValueObject[int | None], ABC):
    value: int | None = field(default=None)

    none_allowed: ClassVar[bool] = True

    error_integer_type: ClassVar[type[IntegerTypeError]] = IntegerTypeError

    def __init_subclass__(
            cls,
            *,
            none_allowed: bool | None = True,
            error_integer_type: type[IntegerTypeError] = IntegerTypeError,
    ) -> None:
        super().__init_subclass__()

        cls.none_allowed = none_allowed
        cls.error_integer_type = error_integer_type

    def __validate__(self) -> None:
        if self.value is None:
            if not self.none_allowed:
                raise self.error_integer_type(
                    context={"type": "integer_type", "value": self.value}
                )

            return

        if isinstance(self.value, bool) or not isinstance(self.value, int):
            raise self.error_integer_type(
                context={"type": "integer_type", "value": self.value}
            )
