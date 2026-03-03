from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class BooleanTypeError(ValidationError):
    message: str = "Input should be a valid boolean"


@dataclass(frozen=True)
class BooleanVO(GenericValueObject[bool | None], ABC):
    value: bool | None = field(default=None)

    none_allowed: ClassVar[bool] = True

    error_boolean_type: ClassVar[type[BooleanTypeError]] = BooleanTypeError

    def __init_subclass__(
            cls,
            *,
            none_allowed: bool | None = True,
            error_boolean_type: type[BooleanTypeError] = BooleanTypeError,
    ) -> None:
        super().__init_subclass__()

        cls.none_allowed = none_allowed
        cls.error_boolean_type = error_boolean_type

    def __validate__(self) -> None:
        if self.value is None:
            if not self.none_allowed:
                raise self.error_boolean_type(
                    context={"type": "boolean_type", "value": self.value}
                )

            return

        if not isinstance(self.value, bool):
            raise self.error_boolean_type(
                context={"type": "boolean_type", "value": self.value}
            )
