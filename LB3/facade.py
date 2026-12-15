from LB5.shop_system import ShopSystem
from LB5.saver import ShopSaver
from LB5.loader import ShopLoader

class ShopFacade:
    """Фасад: единая точка входа для всех действий пользователя."""
    def __init__(self, mediator, factories, logger=None):
        self.mediator = mediator
        self.factories = factories
        self.logger = logger
        self.shop_system = ShopSystem(mediator)

    def _log_user(self, message):
        if self.logger:
            self.logger.log_event('USER', message)

    def set_logger(self, name, filename=None):
        self.logger.set_logger_from_string(name, filename)

    def set_format(self, name):
        self.logger.set_formatter_from_string(name)

    def add_product(self, kind, price, quantity, weight, warehouse=0):
        self._log_user(f'Добавление товара {kind}')
        factory_name = {
            'Smartphone': 'electronics', 'Laptop': 'electronics',
            'Tshirt': 'clothes', 'Jacket': 'clothes',
            'Milk': 'food', 'Bread': 'food',
        }
        if kind not in factory_name:
            raise ValueError('Тип: Smartphone, Laptop, Tshirt, Jacket, Milk или Bread')
        product = self.factories[factory_name[kind]].create_product(kind, price, quantity, weight)
        self.mediator.add_product(product, warehouse)
        return product

    def change_price(self, product_id, price):
        self._log_user(f'Изменение цены товара ID {product_id}')
        return self.mediator.change_price(product_id, price)

    def change_stock(self, product_id, delta):
        self._log_user(f'Изменение остатка товара ID {product_id}')
        return self.mediator.change_stock(product_id, delta)

    def transfer_product(self, product_id, destination):
        self._log_user(f'Перемещение товара ID {product_id}')
        return self.mediator.transfer_product(product_id, destination)

    def remove_product(self, product_id):
        self._log_user(f'Удаление товара ID {product_id}')
        return self.mediator.remove_product(product_id)

    def show_products(self):
        self._log_user('Просмотр товаров')
        return self.mediator.show_products()

    def create_order(self, name, region, rows, delivery, discount=None):
        self._log_user('Создание заказа')
        return self.mediator.create_order(name, region, rows, delivery, discount)

    def pay_order(self, order_id):
        self._log_user(f'Оплата заказа #{order_id}')
        return self.mediator.pay_order(order_id)

    def cancel_order(self, order_id):
        self._log_user(f'Отмена заказа #{order_id}')
        return self.mediator.cancel_order(order_id)

    def ship_order(self, order_id):
        self._log_user(f'Отправка заказа #{order_id}')
        return self.mediator.ship_order(order_id)

    def deliver_order(self, order_id):
        self._log_user(f'Доставка заказа #{order_id}')
        return self.mediator.deliver_order(order_id)

    def show_orders(self):
        self._log_user('Просмотр заказов')
        return self.mediator.show_orders()

    def show_statistics(self):
        self._log_user('Просмотр статистики')
        return self.mediator.show_statistics()

    def save_shop(self, filename):
        ShopSaver.save(self.shop_system, filename)
        if self.logger:
            self.logger.log_event('SAVE', f'Состояние сохранено в {filename}')
        return f'Магазин сохранён в {filename}'

    def load_shop(self, filename):
        try:
            memento = ShopLoader.load(filename)
            self.shop_system.restore(memento)

            if self.logger:
                self.logger.log_event('LOAD', f'Состояние загружено из {filename}')

            return f'Магазин загружен из {filename}'

        except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
            raise ValueError(f'Ошибка загрузки файла: {error}') from error

    def activate_discount(self, name, value=None):
        return self.mediator.activate_discount(name, value)