from pydantic import BaseModel
from pydantic import PostgresDsn
from pydantic import field_validator


class DatabaseSettings(BaseModel):
    url: PostgresDsn
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30

    @field_validator("url")
    def scheme_validator(cls, url: PostgresDsn) -> PostgresDsn:
        if url.scheme != "postgresql+asyncpg":
            raise ValueError("URL scheme should be 'postgresql+asyncpg'.")

        return url
