from typing import ClassVar

from pydantic import Field
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict

from infrastructure.config.particles import AppSettings
from infrastructure.config.particles import DatabaseSettings
from infrastructure.config.particles import KafkaBrokerSettings
from infrastructure.config.particles import LogSettings
from infrastructure.config.particles import UvicornSettings


class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    kafka_broker: KafkaBrokerSettings = Field(default_factory=KafkaBrokerSettings)
    log: LogSettings = Field(default_factory=LogSettings)
    uvicorn: UvicornSettings = Field(default_factory=UvicornSettings)

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )
