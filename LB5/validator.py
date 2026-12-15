"""Проверка сигнатуры, версии, структуры и CRC32 файла сохранения."""
import json
import zlib

from LB5.constants import SIGNATURE, VERSION


class FileValidator:
    @staticmethod
    def validate(filename):
        with open(filename, "r", encoding="utf-8") as file:
            document = json.load(file)
        return FileValidator.validate_document(document)

    @staticmethod
    def validate_document(document):
        if not isinstance(document, dict) or document.get("signature") != SIGNATURE:
            raise ValueError("Неверная сигнатура файла")
        if document.get("version") != VERSION:
            raise ValueError("Неподдерживаемая версия файла")
        if not isinstance(document.get("data"), dict):
            raise ValueError("Неверная структура файла")
        raw = json.dumps(document["data"], ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
        checksum = f"{zlib.crc32(raw) & 0xffffffff:08x}"
        if document.get("checksum") != checksum:
            raise ValueError("Контрольная сумма не совпадает: файл повреждён")
        required = {"products", "warehouse_capacities", "orders", "reservations",
                    "active_discounts", "settings", "turnover", "max_active_orders",
                    "next_product_id", "next_order_id"}
        if not required.issubset(document["data"]):
            raise ValueError("В файле отсутствуют обязательные данные")
        return True

