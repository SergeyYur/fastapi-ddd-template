from dataclasses import dataclass
from typing import Any

from faststream.kafka import KafkaBroker

from infrastructure.log import get_logger
from infrastructure.messaging.broker.kafka_message import KafkaMessage

log = get_logger(__name__)


@dataclass
class KafkaMessageBroker:
    kafka_broker: KafkaBroker

    async def publish_message(self, message: KafkaMessage, topic: str) -> None:
        message_ = self._build_message(message)
        await self._publish_message(message_, topic=topic)

    async def _publish_message(self, message: dict[str, Any], topic: str) -> None:
        await self.kafka_broker.publish(message=message, topic=topic)
        log.debug(event="Message sent", message=message)

    @staticmethod
    def _build_message(message: KafkaMessage) -> dict[str, Any]:
        return message.to_dict()
