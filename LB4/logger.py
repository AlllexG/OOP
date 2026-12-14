from abc import ABC, abstractmethod


class ILogger(ABC):
    @abstractmethod
    def log(self, message):
        pass


class ConsoleLogger(ILogger):
    def log(self, message):
        print(message)


class FileLogger(ILogger):
    def __init__(self, filename):
        if not filename:
            raise ValueError("Нужно указать имя файла")
        self.filename = filename

    def log(self, message):
        # with автоматически закрывает файл даже при исключении.
        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(str(message) + "\n")


class NullLogger(ILogger):
    def log(self, message):
        pass
