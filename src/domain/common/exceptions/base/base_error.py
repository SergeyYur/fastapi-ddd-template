from collections import defaultdict
from dataclasses import dataclass
from dataclasses import field
from typing import Any


@dataclass(eq=True)
class BaseError(Exception):
    code: int = 500
    message: str = "An error occurred"
    context: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.message = self._build_message().format_map(defaultdict(lambda: "[missing]", self.context))

    def __getattr__(self, name: str) -> Any:
        if name in self.context:
            return self.context.get(name, None)

        raise AttributeError(f"{self.__class__.__name__} object has no attribute '{name}'.")

    def _build_message(self) -> str:
        return self.message

    def __str__(self) -> str:
        return self.message
