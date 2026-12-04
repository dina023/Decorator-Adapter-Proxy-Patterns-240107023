from abc import ABC, abstractmethod
import io


class BlobStorage(ABC):
    @abstractmethod
    def upload(self, bucket: str, key: str, data: bytes) -> None:
        pass

    @abstractmethod
    def download(self, bucket: str, key: str) -> bytes:
        pass


class LegacyFtpClient:
    def __init__(self) -> None:
        self._connected = False
        self._cwd = "/"
        self._files: dict[str, bytes] = {}

    def connect(self, host: str) -> None:
        self._connected = True
        print(f"[FTP] Connected to {host}")

    def cwd(self, directory: str) -> None:
        if not self._connected:
            raise RuntimeError("FTP not connected")
        self._cwd = directory.rstrip("/") or "/"

    def stor_binary(self, remote_name: str, stream: io.BufferedReader) -> None:
        if not self._connected:
            raise RuntimeError("FTP not connected")
        full_path = f"{self._cwd}/{remote_name}"
        self._files[full_path] = stream.read()
        print(f"[FTP] Stored {len(self._files[full_path])} bytes at {full_path}")

    def retr_binary(self, remote_name: str, out_stream: io.BufferedWriter) -> None:
        if not self._connected:
            raise RuntimeError("FTP not connected")
        full_path = f"{self._cwd}/{remote_name}"
        if full_path not in self._files:
            raise FileNotFoundError(full_path)
        out_stream.write(self._files[full_path])


class LegacyFtpBlobAdapter(BlobStorage):
    def __init__(self, ftp_client: LegacyFtpClient, host: str = "ftp.legacy.local") -> None:
        self._ftp = ftp_client
        self._host = host

    def _ensure_session(self, bucket: str, key: str) -> tuple[str, str]:
        if not self._ftp._connected:
            self._ftp.connect(self._host)
        parts = [p for p in (bucket, *key.split("/")) if p]
        remote_name = parts[-1]
        remote_dir = "/" + "/".join(parts[:-1])
        self._ftp.cwd(remote_dir)
        return remote_dir, remote_name

    def upload(self, bucket: str, key: str, data: bytes) -> None:
        self._ensure_session(bucket, key)
        buf = io.BufferedReader(io.BytesIO(data))
        self._ftp.stor_binary(key.split("/")[-1], buf)

    def download(self, bucket: str, key: str) -> bytes:
        self._ensure_session(bucket, key)
        raw_out = io.BytesIO()
        buf_out = io.BufferedWriter(raw_out)
        self._ftp.retr_binary(key.split("/")[-1], buf_out)
        buf_out.flush()
        return raw_out.getvalue()


if __name__ == "__main__":
    storage: BlobStorage = LegacyFtpBlobAdapter(LegacyFtpClient())
    payload = b"hello cloud blob over legacy ftp"
    storage.upload("media-bucket", "images/2026/avatar.png", payload)
    fetched = storage.download("media-bucket", "images/2026/avatar.png")
    assert fetched == payload
    print("Downloaded:", fetched.decode("utf-8"))
