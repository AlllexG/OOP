from abc import ABC, abstractmethod


class DiscountStrategy(ABC):
    key = 'discount'

    @abstractmethod
    def apply(self, order):
        pass


class PercentDiscount(DiscountStrategy):
    def __init__(self, percent=10):
        if not 0 <= percent <= 100:
            raise ValueError('Процент должен быть от 0 до 100')

        self.percent = float(percent)
        self.key = f'percent:{self.percent}'

    def apply(self, order):
        order._discount_effects[self.key] = ('percent', self.percent)
        order.recalculate()
        return order


class CashbackDiscount(DiscountStrategy):
    def __init__(self, percent=5):
        if not 0 <= percent <= 100:
            raise ValueError('Cashback должен быть от 0 до 100')

        self.percent = float(percent)
        self.key = f'cashback:{self.percent}'

    def apply(self, order):
        order._discount_effects[self.key] = ('cashback', self.percent)
        order.recalculate()
        return order


class FreeDeliveryDiscount(DiscountStrategy):
    key = 'free_delivery'

    def apply(self, order):
        order._discount_effects[self.key] = ('free_delivery', True)
        order.recalculate()
        return order


class GiftDiscount(DiscountStrategy):
    def __init__(self, gift_name='Подарок'):
        self.gift_name = gift_name
        self.key = f'gift:{gift_name}'

    def apply(self, order):
        order._discount_effects[self.key] = ('gift', self.gift_name)
        order.recalculate()
        return order