import logging
from LB1.atributes import Price
from LB2.deliveries import DeliveryStrategy


class DeliveryProxy(DeliveryStrategy):
    """Proxy: проверяет доступность, пишет лог и кеширует тариф."""
    def __init__(self, real_delivery):
        self.real_delivery = real_delivery
        self._cost_cache = {}
        self.logger = logging.getLogger('delivery.proxy')

    def _cache_key(self, order):
        items = tuple(sorted((item.product.id, item.quantity, item.unit_price, item.unit_weight)
                            for item in order.items))
        return (items, order.customer.region)

    def is_available(self, order):
        # Проверка делается и при попадании в кеш.
        available = self.real_delivery.is_available(order)
        self.logger.info('availability order=%s result=%s', order.id, available)
        return available

    def get_cost(self, order):
        self.logger.info('cost request order=%s', order.id)
        if not self.is_available(order):
            self.logger.warning('delivery denied order=%s', order.id)
            raise ValueError('Доставка недоступна для этого заказа')
        key = self._cache_key(order)
        if key in self._cost_cache:
            self.logger.info('cache hit order=%s', order.id)
            return Price(self._cost_cache[key])
        cost = self.real_delivery.get_cost(order)
        self._cost_cache[key] = cost.value
        self.logger.info('cache miss order=%s cost=%.2f', order.id, cost.value)
        return Price(cost.value)

    def get_estimated_time(self):
        self.logger.info('delivery time request')
        return self.real_delivery.get_estimated_time()