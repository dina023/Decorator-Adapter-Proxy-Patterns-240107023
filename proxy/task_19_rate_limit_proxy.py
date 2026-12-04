from abc import ABC, abstractmethod
from collections import deque
import time


class RateLimitExceededError(Exception):
    pass


class SmsGateway(ABC):
    @abstractmethod
    def send_message(self, recipient: str, text: str) -> str:
        pass


class CarrierSmsGateway(SmsGateway):
    def send_message(self, recipient: str, text: str) -> str:
        msg = f"[Carrier SMS -> {recipient}] {text}"
        print(msg)
        return msg


class RateLimitProxy(SmsGateway):
    def __init__(
        self,
        gateway: SmsGateway,
        client_key: str,
        max_requests: int = 3,
        window_seconds: float = 1.0,
    ) -> None:
        self._gateway = gateway
        self._client_key = client_key
        self._max_requests = max_requests
        self._window = window_seconds
        self._timestamps: deque[float] = deque()

    def _evict_expired(self, now: float) -> None:
        cutoff = now - self._window
        while self._timestamps and self._timestamps[0] <= cutoff:
            self._timestamps.popleft()

    def send_message(self, recipient: str, text: str) -> str:
        now = time.monotonic()
        self._evict_expired(now)
        if len(self._timestamps) >= self._max_requests:
            raise RateLimitExceededError(
                f"Rate limit ({self._max_requests}/{self._window}s) exceeded for client '{self._client_key}'"
            )
        self._timestamps.append(now)
        return self._gateway.send_message(recipient, text)


if __name__ == "__main__":
    sms: SmsGateway = RateLimitProxy(CarrierSmsGateway(), client_key="app_key_1", max_requests=2, window_seconds=0.5)
    sms.send_message("+77010000001", "Code 1111")
    sms.send_message("+77010000002", "Code 2222")
    try:
        sms.send_message("+77010000003", "Code 3333")
    except RateLimitExceededError as err:
        print("Rejected:", err)

    time.sleep(0.55)
    sms.send_message("+77010000003", "Code 3333 after window")
