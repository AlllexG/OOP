"""Создание снимка и восстановление состояния магазина."""
import copy

from LB1.atributes import Price, Quantity, Weight
from LB1.warehouse import Warehouse
from LB1.product import Product
from LB2.customer import Customer
from LB2.order import Order, OrderStatus
from LB2.order_item import OrderItem
from LB2.order_manager import OrderManager
from LB2.delivery_proxy import DeliveryProxy

from LB5.constants import PRODUCT_TYPES, DELIVERY_TYPES
from LB5.memento import ShopMemento


class ShopSystem:
    """Originator: создаёт снимок и восстанавливает магазин."""
    def __init__(self, mediator):
        self.mediator = mediator

    def create_memento(self):
        m = self.mediator
        products = []
        for warehouse_index, warehouse in enumerate(m.warehouses):
            for p in warehouse.products:
                type_name = next((name for name, cls in PRODUCT_TYPES.items()
                                  if isinstance(p, cls)), None)
                if type_name is None:
                    raise ValueError("Неизвестный тип товара")
                products.append({
                    "warehouse": warehouse_index, "type": type_name, "id": p.id,
                    "price": p.price.value, "quantity": p.quantity.value,
                    "weight": p.weight.value
                })

        orders = []
        for order in m.order_manager.orders.values():
            delivery_name = None
            if order.delivery is not None:
                for name, cls in DELIVERY_TYPES.items():
                    if isinstance(order.delivery.real_delivery, cls):
                        delivery_name = name
                        break
            orders.append({
                "id": order.id,
                "customer": {"name": order.customer.name, "region": order.customer.region,
                             "bonus_balance": order.customer.bonus_balance},
                "items": [{"product_id": item.product.id, "quantity": item.quantity,
                           "unit_price": item.unit_price, "unit_weight": item.unit_weight}
                          for item in order.items],
                "status": order.status.value,
                "delivery": delivery_name,
                "discount_effects": order._discount_effects,
                "paid_total": m.order_manager._paid_totals.get(order.id),
                "paid_cashback": m.order_manager._paid_cashbacks.get(order.id)
            })

        data = {
            "products": products,
            "warehouse_capacities": [w.capacity for w in m.warehouses],
            "orders": orders,
            "reservations": {
                str(order_id): [{"product_id": p.id, "quantity": q} for p, q in rows]
                for order_id, rows in m.reservations.items()
            },
            "active_discounts": m.active_discounts,
            "settings": m.shop_settings,
            "turnover": m.order_manager.turnover,
            "max_active_orders": m.order_manager.max_active_orders,
            "next_product_id": max([p["id"] for p in products], default=0) + 1,
            "next_order_id": max(m.order_manager.orders.keys(), default=0) + 1
        }
        return ShopMemento(copy.deepcopy(data))

    def restore(self, memento):
        """Сначала строит новое состояние, затем одной операцией заменяет старое."""
        data = memento.get_data()
        capacities = data["warehouse_capacities"]
        new_warehouses = [Warehouse(capacity) for capacity in capacities]
        products_by_id = {}
        for item in data["products"]:
            cls = PRODUCT_TYPES[item["type"]]
            product = cls(Price(item["price"]), Quantity(item["quantity"]),
                          Weight(item["weight"]))
            product.id = item["id"]
            new_warehouses[item["warehouse"]].add_product(product)
            products_by_id[product.id] = product

        new_manager = OrderManager(data["max_active_orders"], self.mediator.logger)
        new_customers = {}
        new_orders = {}
        for saved in data["orders"]:
            customer_data = saved["customer"]
            key = (customer_data["name"], customer_data["region"])
            customer = new_customers.get(key)
            if customer is None:
                customer = Customer(*key)
                customer.bonus_balance = customer_data["bonus_balance"]
                new_customers[key] = customer

            order = Order(customer)
            order.id = saved["id"]
            order.items = []
            for item_data in saved["items"]:
                product = products_by_id[item_data["product_id"]]
                item = OrderItem.__new__(OrderItem)
                item.product = product
                item.quantity = item_data["quantity"]
                item.unit_price = item_data["unit_price"]
                item.unit_weight = item_data["unit_weight"]
                order.items.append(item)

            order.status = OrderStatus(saved["status"])
            order._discount_effects = saved["discount_effects"]
            order.recalculate()
            delivery_name = saved["delivery"]
            order.delivery = (DeliveryProxy(DELIVERY_TYPES[delivery_name](), self.mediator.logger)
                              if delivery_name else None)
            order.subscribe(new_manager)
            new_orders[order.id] = order
            new_manager.customers[id(customer)] = customer

            if saved["paid_total"] is not None:
                new_manager._paid_totals[order.id] = saved["paid_total"]
            if saved["paid_cashback"] is not None:
                new_manager._paid_cashbacks[order.id] = saved["paid_cashback"]

        new_manager.orders = new_orders
        new_manager.turnover = data["turnover"]
        new_reservations = {}
        for order_id, rows in data["reservations"].items():
            new_reservations[int(order_id)] = [
                (products_by_id[row["product_id"]], row["quantity"]) for row in rows
            ]

        # Замена рабочего состояния только после успешной сборки всех объектов.
        self.mediator.warehouses = new_warehouses
        self.mediator.order_manager = new_manager
        self.mediator.reservations = new_reservations
        self.mediator.customers = new_customers
        self.mediator.active_discounts = data["active_discounts"]
        self.mediator.shop_settings = data["settings"]
        Product.next_id = data["next_product_id"]
        Order.next_id = data["next_order_id"]
        return True

