from typing import Literal

from pydantic import BaseModel
from pydantic import Field


class LogSettings(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(default="INFO")
    json_format: bool = Field(default=False)
