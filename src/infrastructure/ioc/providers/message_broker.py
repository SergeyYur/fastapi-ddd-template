from dishka import Provider
from dishka import Scope
from dishka import provide
from faststream.kafka import KafkaBroker
from faststream.security import SASLScram512

from infrastructure.config import Settings
from infrastructure.messaging.broker import KafkaMessageBroker
from infrastructure.messaging.broker.kafka_message_consumer import KafkaMessageConsumer
from infrastructure.messaging.event_bus import KafkaEventBus


class MessageBrokerProvider(Provider):

    @provide(scope=Scope.APP)
    def get_kafka_broker(self, settings: Settings) -> KafkaBroker:
        if not settings.kafka_broker.auth_enabled:
            return KafkaBroker(
                bootstrap_servers=settings.kafka_broker.bootstrap_servers,
                client_id=settings.kafka_broker.client_id,
                logger=None,
            )

        if settings.kafka_broker.username is None or settings.kafka_broker.password is None:
            raise ValueError(
                "Kafka authentication is enabled but username or password is not provided"
            )

        security = SASLScram512(
            username=settings.kafka_broker.username,
            password=settings.kafka_broker.password.get_secret_value(),
        )

        return KafkaBroker(
            bootstrap_servers=settings.kafka_broker.bootstrap_servers,
            security=security,
            protocol=settings.kafka_broker.protocol,
            client_id=settings.kafka_broker.client_id,
            logger=None,
        )

    @provide(scope=Scope.APP)
    def get_kafka_message_broker(self, kafka_broker: KafkaBroker) -> KafkaMessageBroker:
        return KafkaMessageBroker(kafka_broker=kafka_broker)

    @provide(scope=Scope.REQUEST)
    def get_message_consumer(self, event_bus: KafkaEventBus) -> KafkaMessageConsumer:
        return KafkaMessageConsumer(event_bus=event_bus)
