from abc import ABC, abstractmethod
from dataclasses import dataclass
import time


@dataclass
class ForecastData:
    city_code: str
    summary: str
    fetched_at: float


class ForecastService(ABC):
    @abstractmethod
    def get_forecast(self, city_code: str) -> ForecastData:
        pass


class RemoteWeatherApi(ForecastService):
    def __init__(self) -> None:
        self.call_count = 0

    def get_forecast(self, city_code: str) -> ForecastData:
        self.call_count += 1
        time.sleep(0.05)
        return ForecastData(
            city_code=city_code,
            summary=f"Forecast #{self.call_count} for {city_code}",
            fetched_at=time.monotonic(),
        )


class CachingForecastProxy(ForecastService):
    def __init__(self, remote: ForecastService, ttl_seconds: float = 1.0) -> None:
        self._remote = remote
        self._ttl = ttl_seconds
        self._cache: dict[str, ForecastData] = {}

    def get_forecast(self, city_code: str) -> ForecastData:
        now = time.monotonic()
        cached = self._cache.get(city_code)
        if cached is not None and (now - cached.fetched_at) < self._ttl:
            return cached
        fresh = self._remote.get_forecast(city_code)
        self._cache[city_code] = fresh
        return fresh


if __name__ == "__main__":
    remote = RemoteWeatherApi()
    proxy: ForecastService = CachingForecastProxy(remote, ttl_seconds=0.3)

    print(proxy.get_forecast("ALA"))
    print(proxy.get_forecast("ALA"))
    print("Remote calls after 2 fast reads:", remote.call_count)

    time.sleep(0.35)
    print(proxy.get_forecast("ALA"))
    print("Remote calls after TTL expiry:", remote.call_count)
