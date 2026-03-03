from pydantic import BaseModel


class UvicornSettings(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8000
    workers: int = 1
