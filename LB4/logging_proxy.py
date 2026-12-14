from LB4.logger import ILogger, ConsoleLogger, FileLogger, NullLogger
from LB4.log_event import LogEvent
from LB4.formatters import create_formatter


class LoggingProxy(ILogger):
    def __init__(self, logger=None, formatter=None):
        self.current_logger = logger or ConsoleLogger()
        self.formatter = formatter or create_formatter("text")

    def log(self, event):
        message = self.formatter.format(event)
        self.current_logger.log(message)

    def log_event(self, source, message, level="INFO"):
        event = LogEvent.create(source, message, level)
        self.log(event)

    def set_logger(self, logger):
        self.current_logger = logger

    def set_formatter(self, formatter):
        self.formatter = formatter

    def set_logger_from_string(self, name, filename=None):
        if name == "console":
            self.set_logger(ConsoleLogger())
        elif name == "file":
            if not filename:
                raise ValueError("Для file укажите имя файла")
            self.set_logger(FileLogger(filename))
        elif name == "null":
            self.set_logger(NullLogger())
        else:
            raise ValueError("Логгер: console, file или null")

    def set_formatter_from_string(self, name):
        self.set_formatter(create_formatter(name))
