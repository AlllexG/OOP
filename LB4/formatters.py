from abc import ABC, abstractmethod
import csv
import io
import json


class ILogFormatter(ABC):
    @abstractmethod
    def format(self, event):
        pass


class TextFormatter(ILogFormatter):
    def format(self, event):
        return f"[{event.timestamp}] [{event.level}] [{event.source}] {event.message}"


class JsonFormatter(ILogFormatter):
    def format(self, event):
        data = {
            "timestamp": event.timestamp,
            "level": event.level,
            "source": event.source,
            "message": event.message
        }
        return json.dumps(data, ensure_ascii=False)


class CsvFormatter(ILogFormatter):
    def format(self, event):
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";", lineterminator="")
        writer.writerow([
            event.timestamp,
            event.level,
            event.source,
            event.message.replace("\n", " ").replace("\r", " ")
        ])
        return output.getvalue()


def create_formatter(name):
    formatters = {
        "text": TextFormatter,
        "json": JsonFormatter,
        "csv": CsvFormatter
    }
    if name not in formatters:
        raise ValueError("Формат: text, json или csv")
    return formatters[name]()
