"""Объекты действий пользователя (паттерн Command)."""


class Command:
    def __init__(self, facade, *args):
        self.facade = facade
        self.args = args

    def execute(self):
        raise NotImplementedError


class AddProductCommand(Command):
    def execute(self): return self.facade.add_product(*self.args)

class ChangePriceCommand(Command):
    def execute(self): return self.facade.change_price(*self.args)

class ChangeStockCommand(Command):
    def execute(self): return self.facade.change_stock(*self.args)

class TransferProductCommand(Command):
    def execute(self): return self.facade.transfer_product(*self.args)

class RemoveProductCommand(Command):
    def execute(self): return self.facade.remove_product(*self.args)

class ShowProductsCommand(Command):
    def execute(self): return self.facade.show_products()

class CreateOrderCommand(Command):
    def execute(self): return self.facade.create_order(*self.args)

class PayOrderCommand(Command):
    def execute(self): return self.facade.pay_order(*self.args)

class CancelOrderCommand(Command):
    def execute(self): return self.facade.cancel_order(*self.args)

class ShipOrderCommand(Command):
    def execute(self): return self.facade.ship_order(*self.args)

class DeliverOrderCommand(Command):
    def execute(self): return self.facade.deliver_order(*self.args)

class ShowOrdersCommand(Command):
    def execute(self): return self.facade.show_orders()

class StatisticsCommand(Command):
    def execute(self): return self.facade.show_statistics()

class SetLoggerCommand(Command):
    def execute(self):
        return self.facade.set_logger(*self.args)

class SetFormatCommand(Command):
    def execute(self):
        return self.facade.set_format(*self.args)

class SaveShopCommand(Command):
    def execute(self):
        return self.facade.save_shop(*self.args)


class LoadShopCommand(Command):
    def execute(self):
        return self.facade.load_shop(*self.args)

class ActivateDiscountCommand(Command):
    def execute(self):
        return self.facade.activate_discount(*self.args)
