from domain.common.exceptions.base.base_error import BaseError


class BaseDomainError(BaseError):
    message: str = "A domain error occurred"
