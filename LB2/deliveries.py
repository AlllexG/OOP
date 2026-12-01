from abc import ABC, abstractmethod
from LB1.atributes import Price

class DeliveryStrategy(ABC):
    @abstractmethod
    def get_cost(self, order):
        pass

    @abstractmethod
    def is_available(self, order):
        pass

    @abstractmethod
    def get_estimated_time(self):
        pass

    def set_on_order(self, order):
        order.set_delivery(self)
        return order

    def __lshift__(self, order):
        return self.set_on_order(order)


class CourierDelivery(DeliveryStrategy):
    def __init__(self, allowed_regions=None):
        self.allowed_regions = set(allowed_regions) if allowed_regions else None

    def get_cost(self, order):
        return Price(500)

    def is_available(self, order):
        return order.get_total_weight() <= 20 and (self.allowed_regions is None or order.customer.region in self.allowed_regions)

    def get_estimated_time(self):
        return '1-2 дня'


class PickupDelivery(DeliveryStrategy):
    def get_cost(self, order):
        return Price(0)

    def is_available(self, order):
        return True

    def get_estimated_time(self):
        return '1-3 дня'


class PostDelivery(DeliveryStrategy):
    def __init__(self, allowed_regions=None):
        self.allowed_regions = set(allowed_regions) if allowed_regions else None

    def get_cost(self, order):
        return Price(200)

    def is_available(self, order):
        return order.get_total_weight() <= 10 and (self.allowed_regions is None or order.customer.region in self.allowed_regions)

    def get_estimated_time(self):
        return '5-10 дня'
