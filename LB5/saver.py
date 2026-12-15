"""Запись снимка магазина в JSON-файл."""
import json
import zlib

from LB5.constants import SIGNATURE, VERSION


class ShopSaver:
    @staticmethod
    def save(shop_system, filename):
        memento = shop_system.create_memento()
        raw = json.dumps(memento.data, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
        document = {
            "signature": SIGNATURE,
            "version": VERSION,
            "checksum": f"{zlib.crc32(raw) & 0xffffffff:08x}",
            "data": memento.data
        }
        # Контекстный менеджер закрывает файл даже при исключении.
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(document, file, ensure_ascii=False, indent=2)
        return True

