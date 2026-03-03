from abc import ABC
from dataclasses import dataclass


@dataclass(frozen=True)
class BaseValueObject(ABC):

    def __post_init__(self) -> None:
        self.__validate__()

    def __validate__(self) -> None:
        pass
