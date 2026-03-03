import importlib
from dataclasses import dataclass
from typing import TYPE_CHECKING

from application.common.events import BaseIntegrationEvent
from infrastructure.log import get_logger
from infrastructure.messaging.broker import KafkaMessage

if TYPE_CHECKING:
    from infrastructure.messaging.event_bus import KafkaEventBus

log = get_logger(__name__)


@dataclass
class KafkaMessageConsumer:
    event_bus: "KafkaEventBus"

    async def process(self, message: KafkaMessage) -> None:
        log.info(event="Received message", message=message)

        match message.type:
            case "event":
                class_name: str = message.metadata.get("class_name", "")
                class_path: str = message.metadata.get("class_path", "")
                if not class_name or not class_path:
                    return

                try:
                    module = importlib.import_module(class_path)
                    class_ = getattr(module, class_name)
                except (ValueError, ModuleNotFoundError, AttributeError) as e:
                    log.error(
                        event="Failed to import event class",
                        class_path=class_path,
                        class_name=class_name,
                        error=str(e)
                    )
                    return

                try:
                    integration_event: BaseIntegrationEvent = class_(**message.data)
                except TypeError as e:
                    log.error(
                        event="Failed to instantiate event",
                        class_path=class_path,
                        class_name=class_name,
                        error=str(e),
                        data=message.data
                    )
                    return

                try:
                    await self.event_bus.process(integration_event)
                except Exception as e:
                    log.error(
                        event="Failed to process event",
                        class_path=class_path,
                        class_name=class_name,
                        error=str(e),
                        exc_info=True
                    )
                    return
            case _:
                pass
