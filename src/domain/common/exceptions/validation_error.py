from dataclasses import dataclass

from domain.common.exceptions.base import BaseDomainError


@dataclass(eq=True)
class ValidationError(BaseDomainError):
    code: int = 400
    message: str = "Validation error occurred"
