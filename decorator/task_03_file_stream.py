from abc import ABC, abstractmethod
from pathlib import Path
import base64
import tempfile
import zlib


class DataSource(ABC):
    @abstractmethod
    def write_data(self, payload: bytes) -> None:
        pass

    @abstractmethod
    def read_data(self) -> bytes:
        pass


class FileDataSource(DataSource):
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    def write_data(self, payload: bytes) -> None:
        self._path.write_bytes(payload)

    def read_data(self) -> bytes:
        if not self._path.exists():
            return b""
        return self._path.read_bytes()


class DataSourceDecorator(DataSource, ABC):
    def __init__(self, source: DataSource) -> None:
        self._source = source


class CompressionDecorator(DataSourceDecorator):
    def write_data(self, payload: bytes) -> None:
        compressed = zlib.compress(payload)
        self._source.write_data(compressed)

    def read_data(self) -> bytes:
        raw = self._source.read_data()
        return zlib.decompress(raw) if raw else b""


class EncryptionDecorator(DataSourceDecorator):
    def __init__(self, source: DataSource, key: bytes = b"lab-secret-key") -> None:
        super().__init__(source)
        self._key = key

    def _xor(self, data: bytes) -> bytes:
        return bytes(b ^ self._key[i % len(self._key)] for i, b in enumerate(data))

    def write_data(self, payload: bytes) -> None:
        cipher = self._xor(payload)
        encoded = base64.b64encode(cipher)
        self._source.write_data(encoded)

    def read_data(self) -> bytes:
        encoded = self._source.read_data()
        if not encoded:
            return b""
        cipher = base64.b64decode(encoded)
        return self._xor(cipher)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        file_path = Path(tmp) / "payload.bin"
        writer: DataSource = EncryptionDecorator(CompressionDecorator(FileDataSource(file_path)))
        reader: DataSource = EncryptionDecorator(CompressionDecorator(FileDataSource(file_path)))

        original = b"Design patterns lab test payload " * 10
        writer.write_data(original)
        restored = reader.read_data()
        assert restored == original
        print("Round-trip integrity verified:", restored.decode("utf-8")[:45])
