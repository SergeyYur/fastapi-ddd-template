from enum import StrEnum

from pydantic import BaseModel
from pydantic import SecretStr


class KafkaProtocol(StrEnum):
    PLAINTEXT = "PLAINTEXT"
    SSL = "SSL"
    SASL_PLAINTEXT = "SASL_PLAINTEXT"
    SASL_SSL = "SASL_SSL"


class KafkaBrokerSettings(BaseModel):
    bootstrap_servers: str
    client_id: str
    protocol: KafkaProtocol = KafkaProtocol.PLAINTEXT
    auth_enabled: bool = False
    username: str | None = None
    password: SecretStr | None = None
