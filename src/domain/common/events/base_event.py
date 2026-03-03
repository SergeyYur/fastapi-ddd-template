from abc import ABC
from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from uuid import UUID
from uuid import uuid7


@dataclass(frozen=True)
class BaseEvent(ABC):
    event_guid: UUID = field(init=False, default_factory=lambda: uuid7())
    event_timestamp: datetime = field(init=False, default_factory=lambda: datetime.now(tz=UTC))

    def to_dict(self) -> dict:
        return asdict(self)
