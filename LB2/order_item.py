class OrderItem:
    def __init__(self, product, quantity):
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Количество в заказе должно быть положительным числом")
        stock = product.quantity.value
        if quantity > stock:
            raise ValueError(f'Недостаточно товара на складе: доступно {stock}')
        self.product = product
        self.quantity = quantity

        self.unit_price = round(float(product.price.value), 2)
        self.unit_weight = product.weight.value

    @property
    def line_price(self):
        return round(self.unit_price * self.quantity, 2)

    @property
    def line_weight(self):
        return self.unit_weight * self.quantity

    def __str__(self):
        return f'{self.product.name} x {self.quantity} = {self.line_price:.2f} руб.'


