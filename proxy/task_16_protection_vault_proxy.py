from abc import ABC, abstractmethod
from enum import Enum


class Role(str, Enum):
    VIEWER = "Viewer"
    EDITOR = "Editor"
    ADMIN = "Admin"


class AccessViolationError(PermissionError):
    pass


class DocumentRepository(ABC):
    @abstractmethod
    def read_doc(self, doc_id: str) -> str:
        pass

    @abstractmethod
    def delete_doc(self, doc_id: str) -> None:
        pass


class ConfidentialVault(DocumentRepository):
    def __init__(self, docs: dict[str, str]) -> None:
        self._docs = dict(docs)

    def read_doc(self, doc_id: str) -> str:
        if doc_id not in self._docs:
            raise KeyError(f"Document not found: {doc_id}")
        return self._docs[doc_id]

    def delete_doc(self, doc_id: str) -> None:
        if doc_id not in self._docs:
            raise KeyError(f"Document not found: {doc_id}")
        del self._docs[doc_id]
        print(f"[Vault] Deleted document '{doc_id}'")


class RoleAccessProxy(DocumentRepository):
    def __init__(self, vault: ConfidentialVault, role: Role) -> None:
        self._vault = vault
        self._role = role

    def read_doc(self, doc_id: str) -> str:
        if self._role not in {Role.VIEWER, Role.EDITOR, Role.ADMIN}:
            raise AccessViolationError(f"Role {self._role} cannot read documents")
        return self._vault.read_doc(doc_id)

    def delete_doc(self, doc_id: str) -> None:
        if self._role != Role.ADMIN:
            raise AccessViolationError(f"Role {self._role} is not allowed to delete '{doc_id}'")
        self._vault.delete_doc(doc_id)


if __name__ == "__main__":
    vault = ConfidentialVault({"SEC-01": "Q4 Board Strategy", "SEC-02": "Salary Bands"})

    viewer_proxy: DocumentRepository = RoleAccessProxy(vault, Role.VIEWER)
    print("Viewer read:", viewer_proxy.read_doc("SEC-01"))
    try:
        viewer_proxy.delete_doc("SEC-02")
    except AccessViolationError as err:
        print("Blocked:", err)

    admin_proxy: DocumentRepository = RoleAccessProxy(vault, Role.ADMIN)
    admin_proxy.delete_doc("SEC-02")
