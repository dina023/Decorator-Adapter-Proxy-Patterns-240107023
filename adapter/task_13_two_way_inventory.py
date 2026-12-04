from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class InventoryDto:
    sku: str
    quantity: int


class ModernInventoryService(ABC):
    @abstractmethod
    def update_stock_json(self, dto: InventoryDto) -> None:
        pass

    @abstractmethod
    def get_stock_json(self, sku: str) -> InventoryDto:
        pass


class LegacyErpSystem(ABC):
    @abstractmethod
    def write_fixed_record(self, record: str) -> None:
        pass

    @abstractmethod
    def read_fixed_record(self, sku: str) -> str:
        pass


class BidirectionalInventoryAdapter(ModernInventoryService, LegacyErpSystem):
    # Fixed record format: SKU (12 chars, left-aligned) + QTY (8 digits, zero-padded) = 20 chars
    def __init__(self) -> None:
        self._stock_by_sku: dict[str, int] = {}
        self._syncing = False

    @staticmethod
    def _format_record(sku: str, qty: int) -> str:
        return f"{sku[:12]:<12}{max(0, qty):08d}"

    @staticmethod
    def _parse_record(record: str) -> InventoryDto:
        sku = record[:12].strip()
        qty = int(record[12:20].strip())
        return InventoryDto(sku=sku, quantity=qty)

    def update_stock_json(self, dto: InventoryDto) -> None:
        self._stock_by_sku[dto.sku] = dto.quantity
        if self._syncing:
            return
        self._syncing = True
        try:
            self.write_fixed_record(self._format_record(dto.sku, dto.quantity))
        finally:
            self._syncing = False

    def get_stock_json(self, sku: str) -> InventoryDto:
        return InventoryDto(sku=sku, quantity=self._stock_by_sku.get(sku, 0))

    def write_fixed_record(self, record: str) -> None:
        parsed = self._parse_record(record)
        self._stock_by_sku[parsed.sku] = parsed.quantity
        if self._syncing:
            return
        self._syncing = True
        try:
            self.update_stock_json(parsed)
        finally:
            self._syncing = False

    def read_fixed_record(self, sku: str) -> str:
        return self._format_record(sku, self._stock_by_sku.get(sku, 0))


if __name__ == "__main__":
    bridge = BidirectionalInventoryAdapter()
    bridge.update_stock_json(InventoryDto("SKU-100", 45))
    print("From ERP side:", repr(bridge.read_fixed_record("SKU-100")))

    bridge.write_fixed_record("SKU-100     00000030")
    print("From Modern side:", bridge.get_stock_json("SKU-100"))
