from LB1.atributes import Price
from LB2.deliveries import DeliveryStrategy


class DeliveryProxy(DeliveryStrategy):
    """Proxy: проверяет доступность, пишет лог и кеширует тариф."""
    def __init__(self, real_delivery, logger=None):
        self.real_delivery = real_delivery
        self._cost_cache = {}
        self.logger = logger

    def _log(self, message, level="INFO"):
        if self.logger:
            self.logger.log_event('DELIVERY', message, level)

    def _cache_key(self, order):
        items = tuple(sorted((item.product.id, item.quantity, item.unit_price, item.unit_weight)
                            for item in order.items))
        return (items, order.customer.region)

    def is_available(self, order):
        available = self.real_delivery.is_available(order)
        self._log(f'Проверка доступности заказа #{order.id}: {available}')
        return available

    def get_cost(self, order):
        self._log(f'Запрос стоимости доставки заказа #{order.id}')

        if not self.is_available(order):
            self._log(
                f'Доставка заказа #{order.id} недоступна',
                'WARNING'
            )
            raise ValueError('Доставка недоступна для этого заказа')

        key = self._cache_key(order)

        if key in self._cost_cache:
            self._log(f'Использован кеш стоимости заказа #{order.id}')
            return Price(self._cost_cache[key])

        cost = self.real_delivery.get_cost(order)
        self._cost_cache[key] = cost.value

        self._log(
            f'Рассчитана стоимость доставки заказа #{order.id}: {cost.value:.2f}'
        )

        return Price(cost.value)

    def get_estimated_time(self):
        self._log('Запрос примерного времени доставки')
        return self.real_delivery.get_estimated_time()