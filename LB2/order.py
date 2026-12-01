from enum import Enum
from datetime import datetime
from LB1.atributes import Price
from LB2.discounts import DiscountStrategy
from LB2.order_item import OrderItem
from LB2.observer import OrderEvent


class OrderStatus(Enum):
    PENDING = 'pending'
    PAID = 'paid'
    SHIPPED = 'shipped'
    DELIVERED = 'delivered'
    CANCELLED = 'cancelled'


class Order:
    next_id = 1

    def __init__(self, customer):
        self.id = Order.next_id
        Order.next_id += 1
        self.customer = customer
        self.items = []
        self.status = OrderStatus.PENDING
        self.delivery = None
        self._ovservers = []
        self._discount_effects = {}
        self.discount_ammount = 0.0
        self.cashback_ammount = 0.0
        self.free_delivery = False
        self.gifts = []

    def subscribe(self, observer):
        if observer not in self._ovservers:
            self._ovservers.append(observer)

    def unsubscribe(self, observer):
        if observer not in _ovservers:
            self._ovservers.remove(observer)

    def _notify(self, event):
        for observer in tuple(self._ovservers):
            observer.on_order_event(event)

    def set_status(self, status):
        if isinstance(status, str):
            status = OrderStatus(status)

        allowed = {
            OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
            OrderStatus.PAID: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
            OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
            OrderStatus.DELIVERED: set(),
            OrderStatus.CANCELLED: set(),
        }

        if status == self.status:
            return False

        if status not in allowed[self.status]:
            raise ValueError(f'Недопустимый переход {self.status.value} -> {status.value}')

        old = self.status
        self.status = status
        self._notify(OrderEvent(self.id, old.value, status.value, datetime.now()))
        return True

    def add_item(self, product, quantity):
        if self.status != OrderStatus.PENDING:
            raise ValueError('Изменять можно только черновик заказа')

        self.items.append(OrderItem(product, quantity))
        self.recalculate()
        return self

    def remove_item(self, product_or_id):
        if self.status != OrderStatus.PENDING:
            raise ValueError('Изменять можно только черновик заказа')

        product_id = getattr(product_or_id, 'id', product_or_id)
        for i, item in enumerate(self.items):
            if item.product.id == product_id:
                del self.items[i]
                self.recalculate()
                return self
        raise ValueError('Позиция не найдена')

    def get_items_price(self):
        return round(sum(item.line_price for item in self.items), 2)

    def get_total_weight(self):
        return sum(item.line_weight for item in self.items)

    def recalculate(self):
        subtotal = self.get_items_price()
        percent = sum(value for kind, value in self._discount_effects.values() if kind == 'percent')
        self.discount_amount = round(subtotal * min(percent, 100) / 100, 2)
        after_discount = max(0.0, subtotal - self.discount_amount)

        cashback = sum(value for kind, value in self._discount_effects.values() if kind == 'cashback')
        self.cashback_amount = round(after_discount * min(cashback, 100) / 100, 2)
        self.free_delivery = any(kind == 'free_delivery' for kind, _ in self._discount_effects.values())
        self.gifts = sorted({value for kind, value in self._discount_effects.values() if kind == 'gift'})

    def apply_discount(self, discount):
        if self.status != OrderStatus.PENDING:
            raise ValueError('Изменять можно только черновик заказа')

        discount.apply(self)
        return self

    def set_delivery(self, delivery):
        if self.status != OrderStatus.PENDING:
            raise ValueError('Изменять можно только черновик заказа')
        if not delivery.is_available(self):
            raise ValueError('Доставка недоступна для этого заказа')

        self.delivery = delivery
        return self

    def get_total_price(self):
        goods = max(0.0, self.get_items_price() - self.discount_amount)
        delivery_cost = 0.0
        if self.delivery is not None and not self.free_delivery:
            delivery_cost = self.delivery.get_cost(self).value
        return round(goods + delivery_cost, 2)

    def __add__(self, discount):
        if isinstance(discount, DiscountStrategy):
            return self.apply_discount(discount)
        return NotImplemented

    def __sub__(self, product_or_id):
        if not (hasattr(product_or_id, 'id') or isinstance(product_or_id, int)):
            return NotImplemented
        self.remove_item(product_or_id)
        return self

    def __mul__(self, count):
        if isinstance(count, (int, float)) and count >= 0:
            return round(self.get_total_price() * count, 2)
        return NotImplemented

    def __str__(self):
        rows = ', '.join(str(item) for item in self.items) or 'пусто'
        return (f'Заказ #{self.id} [{self.status.value}], клиент: {self.customer.name}; '
                f'{rows}; вес {self.get_total_weight():.2f} кг; '
                f'сумма {self.get_total_price():.2f} руб.')
