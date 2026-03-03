from abc import ABCMeta
from dataclasses import asdict
from dataclasses import dataclass
from typing import Any


@dataclass
class BaseEntity(metaclass=ABCMeta):

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
