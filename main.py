from LB1.factories import ElectronicsFactory, ClothesFactory, FoodFactory
from LB1.warehouse import Warehouse
from LB3.mediator import ShopMediator
from LB3.facade import ShopFacade
from LB3.chain import build_chain, process_input, HELP
from LB4.logger import ConsoleLogger
from LB4.formatters import TextFormatter
from LB4.logging_proxy import LoggingProxy


def main():
    logger = LoggingProxy(ConsoleLogger(), TextFormatter())

    # Два склада нужны, чтобы показать перемещение товара.
    warehouse = Warehouse(100)
    reserve_warehouse = Warehouse(100)
    mediator = ShopMediator(warehouse, reserve_warehouse, logger)
    factories = {
        'electronics': ElectronicsFactory(),
        'clothes': ClothesFactory(),
        'food': FoodFactory(),
    }
    facade = ShopFacade(mediator, factories, logger)
    chain = build_chain(facade)

    print('Учебный интернет-магазин. Введите help для списка команд.')
    while True:
        try:
            command = input('> ').strip()
            if command.lower() in ('quit', 'exit'):
                break
            result = process_input(command, chain)
            if result is not None:
                print(result)
        except (ValueError, TypeError) as error:
            print('Ошибка:', error)


if __name__ == '__main__':
    main()
