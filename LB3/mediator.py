from LB1.atributes import Quantity, Price
from LB1.warehouse import Warehouse
from LB2.customer import Customer
from LB2.order import OrderStatus
from LB2.order_manager import OrderManager
from LB2.deliveries import CourierDelivery, PickupDelivery, PostDelivery
from LB2.delivery_proxy import DeliveryProxy
from LB2.discounts import PercentDiscount, CashbackDiscount, FreeDeliveryDiscount, GiftDiscount


class ShopMediator:
    """Посредник координирует склад, заказы, доставку и акции."""
    def __init__(self, warehouse, reserve_warehouse=None, logger=None):
        self.warehouses = [warehouse]
        if reserve_warehouse is not None:
            self.warehouses.append(reserve_warehouse)
        self.logger = logger
        self.order_manager = OrderManager(max_active_orders=20, logger=logger)
        self.reservations = {}  # ID заказа -> список (товар, количество)
        self.customers = {}
        self.active_discounts = {}
        self.shop_settings = {
            'region': 'Центр', 'vat_rate': 0.0,
            'default_delivery_type': 'courier', 'warehouse_load_limit': 100
        }


    def activate_discount(self, name, value=None):
        allowed = {'percent', 'cashback', 'free', 'gift'}
        if name not in allowed:
            raise ValueError('Акция: percent, cashback, free или gift')
        self.active_discounts[name] = value if value is not None else True
        return f'Акция {name} активирована'

    def find_product(self, product_id):
        for warehouse in self.warehouses:
            product = warehouse.find_by_id(product_id)
            if product is not None:
                return product, warehouse
        raise ValueError('Товар не найден')

    def add_product(self, product, warehouse_index=0):
        self.warehouses[warehouse_index].add_product(product)
        if self.logger:
            self.logger.log_event('WAREHOUSE', f'{self.warehouses[warehouse_index]}; добавлен товар: {product}')
        return product

    def change_price(self, product_id, value):
        product, _ = self.find_product(product_id)
        old_price = product.price.value
        product.set_price(Price(value))
        if self.logger:
            self.logger.log_event('PRICE', f'{product.name}: {old_price:.2f} -> {product.price.value:.2f}')

    def change_stock(self, product_id, delta):
        product, _ = self.find_product(product_id)
        # Остаток уже уменьшен на количество активных заказов.
        product.quantity.change(delta)
        if self.logger:
            self.logger.log_event('WAREHOUSE', f'{product.name}: изменение остатка на {delta}')

    def remove_product(self, product_id):
        product, warehouse = self.find_product(product_id)
        if self._product_in_active_order(product_id):
            raise ValueError('Нельзя удалить товар из активного заказа')
        warehouse.remove_product(product_id)
        if self.logger:
            self.logger.log_event('WAREHOUSE', f'Товар удалён: {product}')

    def transfer_product(self, product_id, destination_index):
        product, source = self.find_product(product_id)
        if self._product_in_active_order(product_id):
            raise ValueError('Нельзя переместить товар из активного заказа')
        destination = self.warehouses[destination_index]
        source.transfer_product(product_id, destination)
        if self.logger:
            self.logger.log_event('WAREHOUSE', f'Товар перемещён: {product}')

    def _product_in_active_order(self, product_id):
        for order in self.order_manager.orders.values():
            if order.status in (OrderStatus.PENDING, OrderStatus.PAID, OrderStatus.SHIPPED):
                if any(item.product.id == product_id for item in order.items):
                    return True
        return False

    def show_products(self):
        for i, warehouse in enumerate(self.warehouses):
            print(f'Склад {i + 1}:')
            warehouse.show_products()

    def create_order(self, customer_name, region, rows, delivery_name, discount_name=None):
        # Сначала проверяем ВСЕ строки. До успешной проверки склад не меняется.
        totals = {}
        products = {}
        for product_id, amount in rows:
            if not isinstance(amount, int) or amount <= 0:
                raise ValueError('Количество должно быть положительным целым числом')
            product, _ = self.find_product(product_id)
            products[product_id] = product
            totals[product_id] = totals.get(product_id, 0) + amount
        for product_id, amount in totals.items():
            if products[product_id].quantity.value < amount:
                raise ValueError(f'Недостаточно товара ID {product_id}: доступно {products[product_id].quantity.value}')

        customer_key = (customer_name, region)
        customer = self.customers.get(customer_key)
        if customer is None:
            customer = Customer(customer_name, region)
        order = self.order_manager.create_order(customer)
        try:
            for product_id, amount in rows:
                order.add_item(products[product_id], amount)
            delivery = self._make_delivery(delivery_name)
            order.set_delivery(delivery)
            if discount_name:
                order.apply_discount(self._make_discount(discount_name))
        except Exception:
            # Заказ ещё не резервировал остаток, поэтому просто удаляем черновик.
            self.order_manager.orders.pop(order.id, None)
            if not any(o.customer is customer for o in self.order_manager.orders.values()):
                self.order_manager.customers.pop(id(customer), None)
            raise

        self.customers[customer_key] = customer
        for product_id, amount in totals.items():
            products[product_id].quantity.change(-amount)
        self.reservations[order.id] = [(products[k], v) for k, v in totals.items()]
        if self.logger:
            self.logger.log_event('ORDER', f'Создан {order}')
        return order

    def _make_delivery(self, name):
        strategies = {
            'courier': CourierDelivery(),
            'pickup': PickupDelivery(),
            'post': PostDelivery(),
        }
        if name not in strategies:
            raise ValueError('Неизвестная доставка: courier, pickup или post')
        return DeliveryProxy(strategies[name], self.logger)

    def _make_discount(self, name):
        if name == 'percent':
            return PercentDiscount(10)
        if name == 'cashback':
            return CashbackDiscount(5)
        if name == 'free':
            return FreeDeliveryDiscount()
        if name == 'gift':
            return GiftDiscount('Подарок')
        raise ValueError('Неизвестная акция: percent, cashback, free или gift')

    def pay_order(self, order_id):
        order = self.order_manager.get_order(order_id)
        if order.status == OrderStatus.PAID:
            return order
        if order.status != OrderStatus.PENDING:
            raise ValueError('Оплатить можно только созданный заказ')
        if order.delivery is None or not order.delivery.is_available(order):
            raise ValueError('Доставка недоступна')
        order.paid_total = order.get_total_price()  # фиксируем сумму до события Observer
        order.set_status(OrderStatus.PAID)
        return order

    def cancel_order(self, order_id):
        order = self.order_manager.get_order(order_id)
        if order.status not in (OrderStatus.PENDING, OrderStatus.PAID):
            raise ValueError('Отменить можно только заказ до отправки')
        changed = order.set_status(OrderStatus.CANCELLED)
        if changed:
            for product, amount in self.reservations.pop(order_id, []):
                product.quantity.change(amount)
        return order

    def ship_order(self, order_id):
        order = self.order_manager.get_order(order_id)
        if order.status != OrderStatus.PAID:
            raise ValueError('Сначала необходимо оплатить заказ')
        if order.delivery is None or not order.delivery.is_available(order):
            raise ValueError('Доставка недоступна: заказ не отправлен')
        # Проверяем тариф через Proxy до изменения статуса.
        if not order.free_delivery:
            order.delivery.get_cost(order)
        order.set_status(OrderStatus.SHIPPED)
        self.reservations.pop(order_id, None)  # резерв стал окончательным списанием
        return order

    def deliver_order(self, order_id):
        order = self.order_manager.get_order(order_id)
        order.set_status(OrderStatus.DELIVERED)
        return order

    def show_orders(self):
        if not self.order_manager.orders:
            print('Заказов нет')
        for order in self.order_manager.orders.values():
            print(order)

    def show_statistics(self):
        manager = self.order_manager
        print(f'Заказов: {len(manager.orders)}')
        print(f'Активных заказов: {manager.get_active_order_count()}')
        print(f'Клиентов: {manager.get_customer_count()}')
        print(f'Оборот: {manager.get_turnover():.2f} руб.')
