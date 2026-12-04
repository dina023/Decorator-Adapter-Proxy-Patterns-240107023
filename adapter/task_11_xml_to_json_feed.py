from abc import ABC, abstractmethod
import json
import xml.etree.ElementTree as ET


class JsonAnalyticsConsumer(ABC):
    @abstractmethod
    def consume_event(self, json_payload: str) -> None:
        pass


class ConsoleJsonConsumer(JsonAnalyticsConsumer):
    def consume_event(self, json_payload: str) -> None:
        print(json_payload)


class XmlStockTicker:
    def fetch_tick_xml(self) -> str:
        return """
        <tick symbol="AAPL" exchange="NASDAQ">
            <price currency="USD">194.50</price>
            <volume>4821900</volume>
        </tick>
        """


class XmlFeedAdapter:
    def __init__(self, ticker: XmlStockTicker, consumer: JsonAnalyticsConsumer) -> None:
        self._ticker = ticker
        self._consumer = consumer

    def publish_latest_event(self) -> dict:
        raw_xml = self._ticker.fetch_tick_xml()
        root = ET.fromstring(raw_xml)

        price_el = root.find("price")
        volume_el = root.find("volume")

        event = {
            "symbol": root.attrib.get("symbol", "UNKNOWN"),
            "exchange": root.attrib.get("exchange"),
            "price": float(price_el.text) if (price_el is not None and price_el.text) else None,
            "currency": price_el.attrib.get("currency") if price_el is not None else None,
            "volume": int(volume_el.text) if (volume_el is not None and volume_el.text) else 0,
        }
        self._consumer.consume_event(json.dumps(event))
        return event


if __name__ == "__main__":
    adapter = XmlFeedAdapter(XmlStockTicker(), ConsoleJsonConsumer())
    adapter.publish_latest_event()
