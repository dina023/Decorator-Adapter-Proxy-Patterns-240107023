from abc import ABC, abstractmethod
import copy


class ConfigDataset(ABC):
    @abstractmethod
    def get_value(self, key: str) -> object:
        pass

    @abstractmethod
    def set_value(self, key: str, val: object) -> None:
        pass


class HeavyConfigStore(ConfigDataset):
    def __init__(self, initial_data: dict[str, object]) -> None:
        self._data = dict(initial_data)
        print(f"[HeavyConfigStore] Initialized store #{id(self)} with {len(self._data)} keys")

    def get_value(self, key: str) -> object:
        return self._data.get(key)

    def set_value(self, key: str, val: object) -> None:
        self._data[key] = val


class CopyOnWriteProxy(ConfigDataset):
    def __init__(self, shared_store: HeavyConfigStore) -> None:
        self._store = shared_store
        self._owns_private_copy = False

    @property
    def store_id(self) -> int:
        return id(self._store)

    def get_value(self, key: str) -> object:
        return self._store.get_value(key)

    def set_value(self, key: str, val: object) -> None:
        if not self._owns_private_copy:
            cloned_data = copy.deepcopy(self._store._data)
            self._store = HeavyConfigStore(cloned_data)
            self._owns_private_copy = True
        self._store.set_value(key, val)


if __name__ == "__main__":
    shared = HeavyConfigStore({"theme": "dark", "timeout": 30})
    p1 = CopyOnWriteProxy(shared)
    p2 = CopyOnWriteProxy(shared)

    print("Before write -> same underlying store:", p1.store_id == p2.store_id)
    p1.set_value("timeout", 60)

    print("After p1 write -> same underlying store:", p1.store_id == p2.store_id)
    print("p1 timeout:", p1.get_value("timeout"), "| p2 timeout:", p2.get_value("timeout"), "| shared timeout:", shared.get_value("timeout"))
