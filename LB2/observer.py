from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OrderEvent:
    order_id: int
    old_status: str
    new_status: str
    timestamp: datetime

class OrderObserver:
    def on_order_event(self, event):
        raise NotImplementedError
