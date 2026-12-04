from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class CartItem:
    name: str
    unit_price: float
    quantity: int


@dataclass
class PricingContext:
    subtotal: float
    shipping_cost: float = 9.99
    tax_amount: float = 0.0


class CartCalculator(ABC):
    @abstractmethod
    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        pass


class BaseCartCalculator(CartCalculator):
    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        subtotal = sum(item.unit_price * item.quantity for item in items)
        if ctx is not None:
            ctx.subtotal = subtotal
        return subtotal


class CartDecorator(CartCalculator, ABC):
    def __init__(self, calculator: CartCalculator) -> None:
        self._calculator = calculator


class PercentageCouponDecorator(CartDecorator):
    def __init__(self, calculator: CartCalculator, percent_off: float) -> None:
        super().__init__(calculator)
        self._percent_off = percent_off

    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        ctx = ctx or PricingContext(subtotal=0.0)
        self._calculator.calculate_total(items, ctx)
        ctx.subtotal = max(0.0, ctx.subtotal * (1.0 - self._percent_off / 100.0))
        return round(ctx.subtotal + ctx.tax_amount + ctx.shipping_cost, 2)


class FlatVoucherDecorator(CartDecorator):
    def __init__(self, calculator: CartCalculator, voucher_amount: float) -> None:
        super().__init__(calculator)
        self._voucher_amount = voucher_amount

    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        ctx = ctx or PricingContext(subtotal=0.0)
        self._calculator.calculate_total(items, ctx)
        ctx.subtotal = max(0.0, ctx.subtotal - self._voucher_amount)
        return round(ctx.subtotal + ctx.tax_amount + ctx.shipping_cost, 2)


class FreeShippingThresholdDecorator(CartDecorator):
    def __init__(self, calculator: CartCalculator, threshold: float, standard_shipping: float = 9.99) -> None:
        super().__init__(calculator)
        self._threshold = threshold
        self._standard_shipping = standard_shipping

    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        ctx = ctx or PricingContext(subtotal=0.0, shipping_cost=self._standard_shipping)
        self._calculator.calculate_total(items, ctx)
        ctx.shipping_cost = 0.0 if ctx.subtotal >= self._threshold else self._standard_shipping
        return round(ctx.subtotal + ctx.tax_amount + ctx.shipping_cost, 2)


class RegionalTaxDecorator(CartDecorator):
    def __init__(self, calculator: CartCalculator, tax_rate: float) -> None:
        super().__init__(calculator)
        self._tax_rate = tax_rate

    def calculate_total(self, items: list[CartItem], ctx: PricingContext | None = None) -> float:
        ctx = ctx or PricingContext(subtotal=0.0)
        self._calculator.calculate_total(items, ctx)
        ctx.tax_amount = ctx.subtotal * self._tax_rate
        return round(ctx.subtotal + ctx.tax_amount + ctx.shipping_cost, 2)


if __name__ == "__main__":
    cart_items = [CartItem("Mechanical Keyboard", 120.0, 1), CartItem("USB-C Cable", 20.0, 1)]
    ctx = PricingContext(subtotal=0.0, shipping_cost=9.99)

    calc: CartCalculator = BaseCartCalculator()
    calc = PercentageCouponDecorator(calc, percent_off=10.0)
    calc = FlatVoucherDecorator(calc, voucher_amount=16.0)
    calc = FreeShippingThresholdDecorator(calc, threshold=100.0, standard_shipping=9.99)
    calc = RegionalTaxDecorator(calc, tax_rate=0.08)

    total = calc.calculate_total(cart_items, ctx)
    print(f"Discounted Subtotal=${ctx.subtotal:.2f}, Tax=${ctx.tax_amount:.2f}, Shipping=${ctx.shipping_cost:.2f}, Total=${total:.2f}")
