from abc import ABC
from dataclasses import dataclass
from dataclasses import field
from types import TracebackType

from httpx import AsyncClient


@dataclass
class HttpClient(ABC):
    timeout: float = field(default=10.0)
    headers: dict[str, str] = field(default_factory=lambda: {"Content-Type": "application/json"})

    _client: AsyncClient = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._client = AsyncClient(timeout=self.timeout, headers=self.headers)

    async def __aenter__(self) -> "HttpClient":
        await self._client.__aenter__()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self._client.__aexit__(exc_type, exc_val, exc_tb)

    async def aclose(self) -> None:
        await self._client.aclose()
