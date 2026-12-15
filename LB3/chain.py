import shlex
from LB3.commands import (
    AddProductCommand, ChangePriceCommand, ChangeStockCommand,
    TransferProductCommand, RemoveProductCommand, ShowProductsCommand,
    CreateOrderCommand, PayOrderCommand, CancelOrderCommand,
    ShipOrderCommand, DeliverOrderCommand, ShowOrdersCommand,
    StatisticsCommand, SetLoggerCommand, SetFormatCommand,
    SaveShopCommand, LoadShopCommand, ActivateDiscountCommand,
)


class Handler:
    def __init__(self, facade):
        self.facade = facade
        self.next_handler = None

    def set_next(self, handler):
        self.next_handler = handler
        return handler

    def handle(self, words):
        if self.next_handler:
            return self.next_handler.handle(words)
        raise ValueError('Неизвестная команда. Введите help.')


class ProductHandler(Handler):
    def handle(self, w):
        try:
            if w[:2] == ['show', 'products'] and len(w) == 2:
                return ShowProductsCommand(self.facade).execute()
            if w[:2] == ['add', 'product']:
                if len(w) != 7: raise ValueError('Формат: add product TYPE PRICE COUNT WEIGHT WAREHOUSE(1/2)')
                return AddProductCommand(self.facade, w[2], float(w[3]), int(w[4]), float(w[5]), int(w[6])-1).execute()
            if w[:2] == ['price', 'set']:
                if len(w) != 4: raise ValueError('Формат: price set ID PRICE')
                return ChangePriceCommand(self.facade, int(w[2]), float(w[3])).execute()
            if w[:2] == ['stock', 'change']:
                if len(w) != 4: raise ValueError('Формат: stock change ID DELTA')
                return ChangeStockCommand(self.facade, int(w[2]), int(w[3])).execute()
            if w[:2] == ['product', 'move']:
                if len(w) != 4: raise ValueError('Формат: product move ID WAREHOUSE(1/2)')
                return TransferProductCommand(self.facade, int(w[2]), int(w[3])-1).execute()
            if w[:2] == ['product', 'remove']:
                if len(w) != 3: raise ValueError('Формат: product remove ID')
                return RemoveProductCommand(self.facade, int(w[2])).execute()
        except (ValueError, IndexError) as e:
            raise ValueError(f'Неверные аргументы: {e}') from e
        return super().handle(w)


class OrderHandler(Handler):
    def handle(self, w):
        try:
            if w[:2] == ['create', 'order']:
                if len(w) < 5: raise ValueError('Формат: create order "ИМЯ" "РЕГИОН" DELIVERY ID:COUNT [ID:COUNT...] [DISCOUNT]')
                name, region, delivery = w[2], w[3], w[4]
                rows = []
                discount = None
                for part in w[5:]:
                    if ':' in part:
                        a, b = part.split(':', 1)
                        rows.append((int(a), int(b)))
                    else:
                        if discount is not None: raise ValueError('Можно указать только одну акцию')
                        discount = part
                if not rows: raise ValueError('Нужно указать хотя бы один товар ID:COUNT')
                return CreateOrderCommand(self.facade, name, region, rows, delivery, discount).execute()
            actions = {
                'pay': (PayOrderCommand, 2), 'cancel': (CancelOrderCommand, 2),
                'ship': (ShipOrderCommand, 2), 'deliver': (DeliverOrderCommand, 2),
            }
            if w and w[0] in actions:
                cls, size = actions[w[0]]
                if len(w) != size: raise ValueError(f'Формат: {w[0]} ORDER_ID')
                return cls(self.facade, int(w[1])).execute()
            if w[:2] == ['show', 'orders'] and len(w) == 2:
                return ShowOrdersCommand(self.facade).execute()
        except (ValueError, IndexError) as e:
            raise ValueError(f'Неверные аргументы: {e}') from e
        return super().handle(w)


class InfoHandler(Handler):
    def handle(self, w):
        if w[:2] == ['activate', 'discount']:
            if len(w) not in (3, 4):
                raise ValueError('Формат: activate discount TYPE [VALUE]')
            value = float(w[3]) if len(w) == 4 else None
            return ActivateDiscountCommand(self.facade, w[2], value).execute()
        if w and w[0] in ('save', 'load'):
            if len(w) != 2:
                raise ValueError(f'Формат: {w[0]} ИМЯ_ФАЙЛА')
            command = SaveShopCommand if w[0] == 'save' else LoadShopCommand
            return command(self.facade, w[1]).execute()
        if w and w[0] == 'set_logger':
            if len(w) == 2:
                return SetLoggerCommand(self.facade, w[1]).execute()
            if len(w) == 3 and w[1] == 'file':
                return SetLoggerCommand(self.facade, w[1], w[2]).execute()
            raise ValueError('Формат: set_logger console | null | file ИМЯ_ФАЙЛА')
        if w and w[0] == 'set_format':
            if len(w) != 2:
                raise ValueError('Формат: set_format text | json | csv')
            return SetFormatCommand(self.facade, w[1]).execute()
        if w == ['show', 'statistics']:
            return StatisticsCommand(self.facade).execute()
        if w == ['help']:
            print(HELP)
            return
        return super().handle(w)


HELP = '''КОМАНДЫ:
set_logger console | null | file ИМЯ_ФАЙЛА
set_format text | json | csv
add product Smartphone 1000 5 0.5 1  (тип, цена, количество, вес, склад)
Типы: Smartphone, Laptop, Tshirt, Jacket, Milk, Bread
show products
price set ID PRICE
stock change ID DELTA
product move ID WAREHOUSE(1/2)
product remove ID
create order "Анна" "Москва" pickup 1:2 2:1 percent
Доставка: courier, pickup, post. Акция (необязательно): percent, cashback, free, gift
pay ORDER_ID
cancel ORDER_ID
ship ORDER_ID
deliver ORDER_ID
show orders
show statistics
save filename
load filename
help
quit
'''


def build_chain(facade):
    products = ProductHandler(facade)
    orders = OrderHandler(facade)
    info = InfoHandler(facade)
    products.set_next(orders).set_next(info)
    return products


def process_input(text, chain):
    words = shlex.split(text)
    if not words:
        return None
    return chain.handle(words)
