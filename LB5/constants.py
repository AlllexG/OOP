"""Константы и поддерживаемые типы объектов магазина."""
from LB1.products import Smartphone, Laptop, Tshirt, Jacket, Milk, Bread
from LB2.deliveries import CourierDelivery, PickupDelivery, PostDelivery

SIGNATURE = "SHOP_SAVE_V1"
VERSION = 1

PRODUCT_TYPES = {
    "Smartphone": Smartphone, "Laptop": Laptop, "Tshirt": Tshirt,
    "Jacket": Jacket, "Milk": Milk, "Bread": Bread,
}

DELIVERY_TYPES = {
    "courier": CourierDelivery, "pickup": PickupDelivery, "post": PostDelivery,
}
