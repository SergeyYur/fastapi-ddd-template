import logging
import sys
from typing import TYPE_CHECKING

import structlog
from structlog.types import Processor

from infrastructure.log.processors import add_callsite_info_processor
from infrastructure.log.processors import add_process_info_processor
from infrastructure.log.processors import add_thread_info_processor
from infrastructure.log.processors import get_render_processor

if TYPE_CHECKING:
    from infrastructure.config import Settings


LIBRARY_LOGGERS = [
    "uvicorn",
    "uvicorn.error",
    "uvicorn.access",
    "fastapi",
    "sqlalchemy",
    "sqlalchemy.engine",
    "sqlalchemy.pool",
    "faststream",
    "faststream.broker",
    "aiokafka",
    "aiokafka.consumer",
    "aiokafka.producer",
]


def setup_logging(settings: "Settings") -> None:
    processors: list[Processor] = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S.%f", utc=True),
        structlog.contextvars.merge_contextvars,
        structlog.processors.format_exc_info,
        structlog.processors.CallsiteParameterAdder(
            parameters=[
                structlog.processors.CallsiteParameter.FILENAME,
                structlog.processors.CallsiteParameter.LINENO,
                structlog.processors.CallsiteParameter.FUNC_NAME,
            ]
        ),
        structlog.processors.StackInfoRenderer(),
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.UnicodeDecoder(),
        add_callsite_info_processor,
        add_process_info_processor,
        add_thread_info_processor,
    ]

    structlog.configure(
        processors=[
            *processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            get_render_processor(json_format=settings.log.json_format),
        ],
    )

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers = [handler]
    root_logger.setLevel(settings.log.level)

    for logger_name in LIBRARY_LOGGERS:
        lib_logger = logging.getLogger(logger_name)
        lib_logger.handlers = [handler]
        lib_logger.setLevel(settings.log.level)
        lib_logger.propagate = False


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)
