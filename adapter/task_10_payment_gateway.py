from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PaymentResult:
    success: bool
    transaction_id: str
    message: str


class PaymentGatewayError(Exception):
    pass


class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, account_id: str, amount_cents: int) -> PaymentResult:
        pass

    @abstractmethod
    def refund(self, transaction_id: str) -> PaymentResult:
        pass


class StripeSdk:
    def create_charge(self, customer_token: str, cents: int) -> dict:
        if cents <= 0:
            raise RuntimeError("STRIPE_INVALID_AMOUNT")
        return {"id": f"ch_{customer_token}_{cents}", "status": "succeeded"}

    def create_refund(self, charge_id: str) -> dict:
        if not charge_id.startswith("ch_"):
            raise RuntimeError("STRIPE_UNKNOWN_CHARGE")
        return {"id": f"re_{charge_id}", "status": "refunded"}


class PayPalLegacyApi:
    def send_payment_dollars(self, payer_email: str, dollars: float) -> tuple[int, str]:
        if dollars <= 0:
            return (400, "ERR_BAD_AMOUNT")
        return (200, f"PP-{payer_email}-{dollars:.2f}")

    def reverse_payment(self, pp_ref: str) -> tuple[int, str]:
        if not pp_ref.startswith("PP-"):
            return (404, "ERR_NOT_FOUND")
        return (200, f"REF-{pp_ref}")


class StripeSdkAdapter(PaymentGateway):
    def __init__(self, sdk: StripeSdk) -> None:
        self._sdk = sdk

    def charge(self, account_id: str, amount_cents: int) -> PaymentResult:
        try:
            res = self._sdk.create_charge(account_id, amount_cents)
            return PaymentResult(res["status"] == "succeeded", res["id"], res["status"])
        except RuntimeError as exc:
            raise PaymentGatewayError(f"Stripe charge failed: {exc}") from exc

    def refund(self, transaction_id: str) -> PaymentResult:
        try:
            res = self._sdk.create_refund(transaction_id)
            return PaymentResult(res["status"] == "refunded", res["id"], res["status"])
        except RuntimeError as exc:
            raise PaymentGatewayError(f"Stripe refund failed: {exc}") from exc


class PayPalLegacyAdapter(PaymentGateway):
    def __init__(self, legacy_api: PayPalLegacyApi) -> None:
        self._api = legacy_api

    def charge(self, account_id: str, amount_cents: int) -> PaymentResult:
        code, ref = self._api.send_payment_dollars(account_id, amount_cents / 100.0)
        if code != 200:
            raise PaymentGatewayError(f"PayPal charge error ({code}): {ref}")
        return PaymentResult(True, ref, "succeeded")

    def refund(self, transaction_id: str) -> PaymentResult:
        code, ref = self._api.reverse_payment(transaction_id)
        if code != 200:
            raise PaymentGatewayError(f"PayPal refund error ({code}): {ref}")
        return PaymentResult(True, ref, "refunded")


if __name__ == "__main__":
    stripe: PaymentGateway = StripeSdkAdapter(StripeSdk())
    paypal: PaymentGateway = PayPalLegacyAdapter(PayPalLegacyApi())

    r1 = stripe.charge("cus_42", 2599)
    r2 = paypal.charge("buyer@example.com", 2599)
    print("Stripe:", r1, "-> Refund:", stripe.refund(r1.transaction_id))
    print("PayPal:", r2, "-> Refund:", paypal.refund(r2.transaction_id))
