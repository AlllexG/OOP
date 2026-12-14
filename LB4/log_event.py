from dataclasses import dataclass
from datetime import datetime


@dataclass
class LogEvent:
    timestamp: str
    level: str
    source: str
    message: str

    @staticmethod
    def create(source, message, level="INFO"):
        return LogEvent(
            datetime.now().isoformat(timespec="seconds"),
            level,
            source,
            str(message)
        )
