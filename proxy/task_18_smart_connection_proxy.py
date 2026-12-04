from abc import ABC, abstractmethod
from datetime import datetime, timezone


class DatabaseChannel(ABC):
    @abstractmethod
    def execute(self, statement: str) -> str:
        pass

    @abstractmethod
    def release(self) -> None:
        pass


class PhysicalDbConnection(DatabaseChannel):
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        self.is_open = True
        print(f"[DB] Opened physical connection to {dsn}")

    def execute(self, statement: str) -> str:
        if not self.is_open:
            raise RuntimeError("Physical connection is already closed")
        return f"RESULT({statement})"

    def release(self) -> None:
        if self.is_open:
            self.is_open = False
            print(f"[DB] Closed physical connection to {self.dsn}")


class SmartConnectionProxy(DatabaseChannel):
    def __init__(self, physical: PhysicalDbConnection, initial_refs: int = 1) -> None:
        self._physical = physical
        self._ref_count = initial_refs
        self.audit_log: list[str] = []

    def acquire(self) -> "SmartConnectionProxy":
        if not self._physical.is_open:
            raise RuntimeError("Cannot acquire reference on closed connection")
        self._ref_count += 1
        return self

    @property
    def ref_count(self) -> int:
        return self._ref_count

    def execute(self, statement: str) -> str:
        if self._ref_count <= 0:
            raise RuntimeError("Connection proxy has no active references")
        ts = datetime.now(timezone.utc).isoformat()
        self.audit_log.append(f"[{ts}] {statement}")
        print(f"[Audit {ts}] {statement}")
        return self._physical.execute(statement)

    def release(self) -> None:
        if self._ref_count > 0:
            self._ref_count -= 1
            if self._ref_count == 0:
                self._physical.release()


if __name__ == "__main__":
    phys = PhysicalDbConnection("postgres://localhost:5432/app")
    handle1 = SmartConnectionProxy(phys, initial_refs=1)
    handle2 = handle1.acquire()

    handle1.execute("SELECT * FROM users")
    handle2.execute("UPDATE users SET active = true")
    print("Active refs:", handle1.ref_count, "| Open:", phys.is_open)

    handle1.release()
    print("After 1st release -> refs:", handle1.ref_count, "| Open:", phys.is_open)

    handle2.release()
    print("After 2nd release -> refs:", handle1.ref_count, "| Open:", phys.is_open)
