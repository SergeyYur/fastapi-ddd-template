from structlog.typing import EventDict
from structlog.typing import Processor
from structlog.typing import WrappedLogger

CYAN = "\033[36m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
DIM = "\033[2m"
RESET = "\033[0m"

LEVEL_COLORS = {
    "DEBUG": "\033[32m",
    "INFO": "\033[32m",
    "WARNING": "\033[33m",
    "WARN": "\033[33m",
    "ERROR": "\033[31m",
    "CRITICAL": "\033[31m",
}


class ConsoleRenderer(Processor):

    def __call__(
        self, logger: WrappedLogger, method_name: str, event_dict: EventDict
    ) -> str:
        timestamp = event_dict.pop("timestamp", "")
        level = event_dict.pop("level", "").upper()
        logger_name = event_dict.pop("logger", "")
        process = event_dict.pop("process", "")
        process_name = event_dict.pop("process_name", "")
        thread = event_dict.pop("thread", "")
        thread_name = event_dict.pop("thread_name", "")
        filename = event_dict.pop("filename", "")
        lineno = event_dict.pop("lineno", "")
        func_name = event_dict.pop("func_name", "")
        event = event_dict.pop("event", "")

        level_color = LEVEL_COLORS.get(level, RESET)

        extra = ""
        if event_dict:
            extra_parts = [f"{k}={v!r}" for k, v in event_dict.items() if not k.startswith("_")]
            if extra_parts:
                extra = f" {DIM}| {' '.join(extra_parts)}{RESET}"

        callsite = ""
        if filename and lineno and func_name:
            callsite = f"{BLUE}{filename}:{lineno}:{func_name}{RESET}"

        return (
            f"{level_color}[{timestamp}]{RESET} "
            f"{level_color}[{level:<8}]{RESET} "
            f"{YELLOW}[{process_name} (PID={process}) - {thread_name} (TID={thread})]{RESET} "
            f"{CYAN}[{logger_name} | {callsite}]{RESET} "
            f"{event}{extra}"
        )
