import logging
from LB2.observer import OrderObserver
from LB2.order import Order, OrderStatus


class OrderManager(OrderObserver):
    ACTIVE = {OrderStatus.PENDING, OrderStatus.PAID, OrderStatus.SHIPPED}

    def __init__(self, max_active_orders=5):
        if max_active_orders < 1:
            raise ValueError('Лимит активных заказов должен быть положительным')
        self.orders = {}
        self.customers = {}
        self.turnover = 0.0
        self.max_active_orders = max_active_orders
        self._paid_totals = {}
        self._paid_cashbacks = {}
        self.logger = logging.getLogger('order.manager')


    def create_order(self, customer):
        active = sum(order.status in self.ACTIVE for order in self.orders.values())
        if active >= self.max_active_orders:
            raise ValueError('Достигнут общий лимит активных заказов')
        order = Order(customer)
        order.subscribe(self)
        self.orders[order.id] = order
        self.customers[id(customer)] = customer
        self.logger.info('order created id=%s', order.id)
        return order


    def get_order(self, order_id):
        if order_id not in self.orders:
            raise ValueError('Заказ не найден')
        return self.orders[order_id]


    def update_status(self, order, status):
        return order.set_status(status)


    def on_order_event(self, event):
        self.logger.info('order=%s status %s -> %s', event.order_id, event.old_status, event.new_status)
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.new_status == OrderStatus.PAID.value and order.id not in self._paid_totals:
            total = order.get_total_price()
            self._paid_totals[order.id] = total
            self.turnover = round(self.turnover + total, 2)
            self._paid_cashbacks[order.id] = order.cashback_amount
            order.customer.bonus_balance += order.cashback_amount
        elif event.new_status == OrderStatus.CANCELLED.value:
            paid = self._paid_totals.pop(order.id, 0.0)
            self.turnover = round(self.turnover - paid, 2)
            cashback = self._paid_cashbacks.pop(order.id, 0.0)
            order.customer.bonus_balance = round(order.customer.bonus_balance - cashback, 2)


    def get_turnover(self):
        return self.turnover

    def get_customer_count(self):
        return len(self.customers)

    def get_active_order_count(self):
        return sum(order.status in self.ACTIVE for order in self.orders.values())
