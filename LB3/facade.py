class ShopFacade:
    """Фасад: единая точка входа для всех действий пользователя."""
    def __init__(self, mediator, factories):
        self.mediator = mediator
        self.factories = factories

    def add_product(self, kind, price, quantity, weight, warehouse=0):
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
        return self.mediator.change_price(product_id, price)

    def change_stock(self, product_id, delta):
        return self.mediator.change_stock(product_id, delta)

    def transfer_product(self, product_id, destination):
        return self.mediator.transfer_product(product_id, destination)

    def remove_product(self, product_id):
        return self.mediator.remove_product(product_id)

    def show_products(self):
        return self.mediator.show_products()

    def create_order(self, name, region, rows, delivery, discount=None):
        return self.mediator.create_order(name, region, rows, delivery, discount)

    def pay_order(self, order_id):
        return self.mediator.pay_order(order_id)

    def cancel_order(self, order_id):
        return self.mediator.cancel_order(order_id)

    def ship_order(self, order_id):
        return self.mediator.ship_order(order_id)

    def deliver_order(self, order_id):
        return self.mediator.deliver_order(order_id)

    def show_orders(self):
        return self.mediator.show_orders()

    def show_statistics(self):
        return self.mediator.show_statistics()
