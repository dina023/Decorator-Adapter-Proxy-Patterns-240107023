from abc import ABC, abstractmethod


class Beverage(ABC):
    @abstractmethod
    def get_description(self) -> str:
        pass

    @abstractmethod
    def get_cost(self) -> float:
        pass


class HouseBlend(Beverage):
    def get_description(self) -> str:
        return "House Blend"

    def get_cost(self) -> float:
        return 2.50


class DarkRoast(Beverage):
    def get_description(self) -> str:
        return "Dark Roast"

    def get_cost(self) -> float:
        return 2.75


class CondimentDecorator(Beverage, ABC):
    def __init__(self, beverage: Beverage) -> None:
        self._beverage = beverage


class SteamedMilk(CondimentDecorator):
    def get_description(self) -> str:
        return f"{self._beverage.get_description()}, Steamed Milk"

    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.60


class CaramelDrizzle(CondimentDecorator):
    def get_description(self) -> str:
        return f"{self._beverage.get_description()}, Caramel Drizzle"

    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.75


class WhippedCream(CondimentDecorator):
    def get_description(self) -> str:
        return f"{self._beverage.get_description()}, Whipped Cream"

    def get_cost(self) -> float:
        return self._beverage.get_cost() + 0.50


if __name__ == "__main__":
    order: Beverage = DarkRoast()
    order = SteamedMilk(order)
    order = CaramelDrizzle(order)
    order = WhippedCream(order)
    print(f"{order.get_description()} -> ${order.get_cost():.2f}")
