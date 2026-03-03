from pydantic import BaseModel


class AppSettings(BaseModel):
    name: str = "Asya FastAPI Template"
    version: str = "0.1.0"
    debug: bool = False
    cors_origins: list[str] = ["*"]
