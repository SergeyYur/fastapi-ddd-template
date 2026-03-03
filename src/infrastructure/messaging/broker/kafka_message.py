from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import field
from typing import Any
from uuid import UUID
from uuid import uuid7


@dataclass(frozen=True, kw_only=True)
class KafkaMessage:
    guid: UUID = field(default_factory=uuid7)
    type: str = field(default="message")
    data: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
