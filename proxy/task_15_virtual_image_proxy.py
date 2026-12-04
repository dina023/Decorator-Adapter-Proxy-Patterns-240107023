from abc import ABC, abstractmethod
import time


class Graphic(ABC):
    @abstractmethod
    def display(self) -> None:
        pass

    @abstractmethod
    def get_dimensions(self) -> tuple[int, int]:
        pass


class HighResImage(Graphic):
    def __init__(self, file_path: str, width: int, height: int) -> None:
        self.file_path = file_path
        self._width = width
        self._height = height
        self._load_from_disk()

    def _load_from_disk(self) -> None:
        time.sleep(0.5)
        print(f"[Disk I/O] Loaded high-res image from {self.file_path}")

    def display(self) -> None:
        print(f"Displaying {self.file_path} ({self._width}x{self._height})")

    def get_dimensions(self) -> tuple[int, int]:
        return (self._width, self._height)


class ImageProxy(Graphic):
    def __init__(self, file_path: str, width: int, height: int) -> None:
        self._file_path = file_path
        self._width = width
        self._height = height
        self._real_image: HighResImage | None = None

    def get_dimensions(self) -> tuple[int, int]:
        if self._real_image is not None:
            return self._real_image.get_dimensions()
        return (self._width, self._height)

    def display(self) -> None:
        if self._real_image is None:
            self._real_image = HighResImage(self._file_path, self._width, self._height)
        self._real_image.display()


if __name__ == "__main__":
    img: Graphic = ImageProxy("gallery/panorama_8k.jpg", 7680, 4320)
    print("Dimensions:", img.get_dimensions())
    img.display()
    img.display()
