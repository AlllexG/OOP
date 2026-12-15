"""Снимок состояния магазина (паттерн Memento)."""
from LB5.constants import VERSION


class ShopMemento:
    """Хранит независимую копию состояния магазина."""
    def __init__(self, data, version=VERSION, checksum=""):
        self.data = data
        self.version = version
        self.checksum = checksum

    def get_data(self):
        return self.data
