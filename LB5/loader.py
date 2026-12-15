"""Чтение и проверка файла сохранения."""
import json

from LB5.memento import ShopMemento
from LB5.validator import FileValidator


class ShopLoader:
    @staticmethod
    def load(filename):
        with open(filename, "r", encoding="utf-8") as file:
            document = json.load(file)
        FileValidator.validate_document(document)
        return ShopMemento(document["data"], document["version"], document["checksum"])

