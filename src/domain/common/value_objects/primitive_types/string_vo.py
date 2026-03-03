from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from typing import ClassVar

from domain.common.exceptions import ValidationError
from domain.common.value_objects.base import GenericValueObject


@dataclass(eq=True)
class StringTypeError(ValidationError):
    message: str = "Input should be a valid string"


@dataclass(eq=True)
class StringTooLongError(ValidationError):
    message: str = "String should have at most {max_length} characters"


@dataclass(eq=True)
class StringTooShortError(ValidationError):
    message: str = "String should have at least {min_length} characters"


@dataclass(frozen=True)
class StringVO(GenericValueObject[str], ABC):
    value: str = field(default="")

    min_length: ClassVar[int] = 0
    max_length: ClassVar[int | None] = None

    error_string_type: ClassVar[type[StringTypeError]] = StringTypeError
    error_string_too_short: ClassVar[type[StringTooShortError]] = StringTooShortError
    error_string_too_long: ClassVar[type[StringTooLongError]] = StringTooLongError

    def __init_subclass__(
            cls,
            *,
            min_length: int = 0,
            max_length: int | None = None,
            error_string_type: type[StringTypeError] = StringTypeError,
            error_string_too_short: type[StringTooShortError] = StringTooShortError,
            error_string_too_long: type[StringTooLongError] = StringTooLongError,
    ) -> None:
        super().__init_subclass__()

        cls.min_length = min_length
        cls.max_length = max_length
        cls.error_string_type = error_string_type
        cls.error_string_too_short = error_string_too_short
        cls.error_string_too_long = error_string_too_long

    def __validate__(self) -> None:
        if not isinstance(self.value, str):
            raise self.error_string_type(
                context={"type": "string_type", "value": self.value}
            )

        if len(self.value) < self.min_length:
            raise self.error_string_too_short(
                context={"type": "string_too_short", "value": self.value, "min_length": self.min_length}
            )

        if self.max_length and len(self.value) > self.max_length:
            raise self.error_string_too_long(
                context={"type": "string_too_long", "value": self.value, "max_length": self.max_length}
            )
