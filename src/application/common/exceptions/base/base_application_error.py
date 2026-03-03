from dataclasses import dataclass

from domain.common.exceptions import BaseError


@dataclass(eq=True)
class BaseApplicationError(BaseError):
    message: str = "An application error occurred"
