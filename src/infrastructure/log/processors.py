import os
import threading
from collections.abc import Callable
from typing import Any

import orjson
import structlog
from structlog.typing import EventDict
from structlog.typing import WrappedLogger

from infrastructure.log.renderers import ConsoleRenderer

ProcessorType = Callable[[WrappedLogger, str, EventDict], str | bytes]



def add_callsite_info_processor(logger: WrappedLogger, method_name: str, event_dict: EventDict) -> EventDict:
    record = event_dict.get("_record")

    if record is not None:
        event_dict.setdefault("filename", record.filename)
        event_dict.setdefault("lineno", record.lineno)
        event_dict.setdefault("func_name", record.funcName)

    return event_dict


def add_process_info_processor(logger: WrappedLogger, method_name: str, event_dict: EventDict) -> EventDict:
    record = event_dict.get("_record")

    if record is not None:
        event_dict["process"] = record.process
        event_dict["process_name"] = record.processName
    else:
        event_dict["process"] = os.getpid()
        event_dict["process_name"] = "MainProcess"

    return event_dict


def add_thread_info_processor(logger: WrappedLogger, method_name: str, event_dict: EventDict) -> EventDict:
    record = event_dict.get("_record")

    if record:
        event_dict["thread"] = record.thread
        event_dict["thread_name"] = record.threadName
    else:
        current_thread = threading.current_thread()
        event_dict["thread"] = current_thread.ident
        event_dict["thread_name"] = current_thread.name

    return event_dict


def get_render_processor(json_format: bool) -> ProcessorType:

    def serializer(data: Any, default: Any) -> str:
        return orjson.dumps(data).decode()

    if json_format:
        return structlog.processors.JSONRenderer(serializer=serializer)

    return ConsoleRenderer()
