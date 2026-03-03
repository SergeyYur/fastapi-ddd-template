from abc import ABC
from dataclasses import dataclass
from dataclasses import field

from dishka import AsyncContainer


@dataclass(eq=False)
class BaseMediator(ABC):
    container: AsyncContainer = field(repr=False)
