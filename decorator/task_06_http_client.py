from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import time


@dataclass
class HttpRequest:
    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class HttpResponse:
    status_code: int
    body: str


class TransientHttpError(Exception):
    pass


class HttpClient(ABC):
    @abstractmethod
    def execute(self, request: HttpRequest) -> HttpResponse:
        pass


class CoreHttpClient(HttpClient):
    def __init__(self, fail_times: int = 2) -> None:
        self._fail_times = fail_times
        self._attempts = 0

    def execute(self, request: HttpRequest) -> HttpResponse:
        self._attempts += 1
        if "Authorization" not in request.headers:
            return HttpResponse(status_code=401, body="Missing Authorization header")
        if self._attempts <= self._fail_times:
            raise TransientHttpError(f"Attempt {self._attempts} failed transiently")
        return HttpResponse(status_code=200, body=f"OK ({request.headers['Authorization']})")


class HttpClientDecorator(HttpClient, ABC):
    def __init__(self, client: HttpClient) -> None:
        self._client = client


class BearerAuthDecorator(HttpClientDecorator):
    def __init__(self, client: HttpClient, token_provider: callable) -> None:
        super().__init__(client)
        self._token_provider = token_provider

    def execute(self, request: HttpRequest) -> HttpResponse:
        request.headers["Authorization"] = f"Bearer {self._token_provider()}"
        return self._client.execute(request)


class RetryBackoffDecorator(HttpClientDecorator):
    def __init__(self, client: HttpClient, max_retries: int = 3, base_delay: float = 0.05) -> None:
        super().__init__(client)
        self._max_retries = max_retries
        self._base_delay = base_delay

    def execute(self, request: HttpRequest) -> HttpResponse:
        for attempt in range(self._max_retries + 1):
            try:
                return self._client.execute(request)
            except TransientHttpError:
                if attempt == self._max_retries:
                    raise
                time.sleep(self._base_delay * (2 ** attempt))
        raise AssertionError("Unreachable")


class RequestMetricsDecorator(HttpClientDecorator):
    def __init__(self, client: HttpClient) -> None:
        super().__init__(client)
        self.last_latency_ms: float = 0.0

    def execute(self, request: HttpRequest) -> HttpResponse:
        start = time.perf_counter()
        try:
            return self._client.execute(request)
        finally:
            self.last_latency_ms = (time.perf_counter() - start) * 1000.0


if __name__ == "__main__":
    authed_core = BearerAuthDecorator(CoreHttpClient(fail_times=2), lambda: "tok_abc123")
    retrying_client = RetryBackoffDecorator(authed_core, max_retries=3, base_delay=0.05)
    metrics_client = RequestMetricsDecorator(retrying_client)

    resp = metrics_client.execute(HttpRequest("GET", "https://api.example.com/items"))
    print(f"Status={resp.status_code}, Body={resp.body}, Latency={metrics_client.last_latency_ms:.1f}ms")
