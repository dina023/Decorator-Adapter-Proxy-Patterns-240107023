from abc import ABC, abstractmethod


class WeatherDisplay(ABC):
    @abstractmethod
    def get_temperature_c(self) -> float:
        pass

    @abstractmethod
    def get_wind_speed_kmh(self) -> float:
        pass


class FahrenheitWeatherStation:
    def __init__(self, temp_f: float, wind_mph: float) -> None:
        self._temp_f = temp_f
        self._wind_mph = wind_mph

    def read_fahrenheit(self) -> float:
        return self._temp_f

    def read_wind_mph(self) -> float:
        return self._wind_mph


class LegacySensorAdapter(WeatherDisplay):
    def __init__(self, station: FahrenheitWeatherStation) -> None:
        self._station = station

    def get_temperature_c(self) -> float:
        return (self._station.read_fahrenheit() - 32.0) * (5.0 / 9.0)

    def get_wind_speed_kmh(self) -> float:
        return self._station.read_wind_mph() * 1.609344


if __name__ == "__main__":
    legacy_station = FahrenheitWeatherStation(temp_f=68.0, wind_mph=15.0)
    display: WeatherDisplay = LegacySensorAdapter(legacy_station)
    print(f"Temp: {display.get_temperature_c():.1f} C, Wind: {display.get_wind_speed_kmh():.1f} km/h")
