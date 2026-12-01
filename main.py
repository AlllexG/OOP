import logging
from LB2.customer import Customer
from LB1.products import Smartphone, Laptop, Tshirt, Jacket, Milk, Bread
from LB1.atributes import Price, Quantity, Weight
from LB2.order_manager import OrderManager
from LB2.deliveries import CourierDelivery, PickupDelivery, PostDelivery
from LB2.delivery_proxy import DeliveryProxy
from LB2.discounts import PercentDiscount, CashbackDiscount, FreeDeliveryDiscount, GiftDiscount


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s [%(name)s] %(message)s')
    manager = OrderManager(max_active_orders=3)
    customer = Customer('Анна', 'Москва')
    bread = Bread(Price(250), Quantity(10), Weight(0.5))
    milk = Milk(Price(400), Quantity(5), Weight(0.3))

    order = manager.create_order(customer)
    order.add_item(bread, 2).add_item(milk, 1)
    print(order)
    order + PercentDiscount(10)
    print(order)
    delivery = DeliveryProxy(CourierDelivery({'Москва', 'Казань'}))
    delivery << order
    print(order)
    print('Срок:', delivery.get_estimated_time())
    print('Сумма с доставкой:', order.get_total_price())
    print('Повторный расчёт (cache):', order.get_total_price())

    manager.update_status(order, 'paid')
    manager.update_status(order, 'paid')  # повторный вызов не удваивает оборот
    print('Оборот:', manager.get_turnover())
    manager.update_status(order, 'shipped')
    manager.update_status(order, 'delivered')

    second = manager.create_order(customer)
    second.add_item(bread, 1)
    second + CashbackDiscount(5)
    second + FreeDeliveryDiscount()
    second + GiftDiscount('Подарочная ложка')
    second << PickupDelivery() if hasattr(second, '__lshift__') else second.set_delivery(DeliveryProxy(PickupDelivery()))
    print(second)
    manager.update_status(second, 'cancelled')

    # Почтовая стратегия и отказ Proxy по весу: демонстрация доступности.
    heavy = Laptop(Price(1000), Quantity(3), Weight(12))
    third = manager.create_order(customer)
    third.add_item(heavy, 1)
    post = DeliveryProxy(PostDelivery())
    print('Почта доступна для 12 кг:', post.is_available(third))
    try:
        third.set_delivery(post)
    except ValueError as error:
        print('Ожидаемый отказ:', error)

    print('Клиентов:', manager.get_customer_count())
    print('Активных заказов:', manager.get_active_order_count())


if __name__ == '__main__':
    main()
