from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
import time


@dataclass
class ItemAvailability:
    item_id: str
    in_stock: bool
    quantity: int


class TimeoutRpcError(TimeoutError):
    pass


class InventoryLookup(ABC):
    @abstractmethod
    def check_availability(self, item_id: str) -> ItemAvailability:
        pass


class SimulatedSocketServer:
    def __init__(self, inventory: dict[str, int], drop_first_n: int = 1) -> None:
        self._inventory = inventory
        self._drop_first_n = drop_first_n
        self._calls = 0

    def send_frame(self, raw_payload: str) -> str:
        self._calls += 1
        if self._calls <= self._drop_first_n:
            raise TimeoutRpcError(f"Socket read timed out on frame #{self._calls}")
        req = json.loads(raw_payload)
        item_id = req["item_id"]
        qty = self._inventory.get(item_id, 0)
        resp = {"item_id": item_id, "in_stock": qty > 0, "quantity": qty}
        return json.dumps(resp)


class RemoteInventoryProxy(InventoryLookup):
    def __init__(
        self,
        socket_server: SimulatedSocketServer,
        max_retries: int = 2,
        retry_delay: float = 0.02,
    ) -> None:
        self._socket = socket_server
        self._max_retries = max_retries
        self._retry_delay = retry_delay

    def check_availability(self, item_id: str) -> ItemAvailability:
        payload = json.dumps({"rpc": "check_availability", "item_id": item_id})
        for attempt in range(self._max_retries + 1):
            try:
                raw_resp = self._socket.send_frame(payload)
                data = json.loads(raw_resp)
                return ItemAvailability(
                    item_id=data["item_id"],
                    in_stock=bool(data["in_stock"]),
                    quantity=int(data["quantity"]),
                )
            except TimeoutRpcError:
                if attempt == self._max_retries:
                    raise
                time.sleep(self._retry_delay)
        raise AssertionError("Unreachable")


if __name__ == "__main__":
    server = SimulatedSocketServer({"ITEM-9": 14, "ITEM-0": 0}, drop_first_n=1)
    client: InventoryLookup = RemoteInventoryProxy(server, max_retries=2, retry_delay=0.02)

    avail = client.check_availability("ITEM-9")
    print("RPC Result:", avail)
