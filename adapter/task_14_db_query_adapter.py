from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class FilterPredicate:
    field: str
    op: str  # "eq", "gt", "lt", "in"
    value: object


@dataclass
class QueryPage:
    items: list[dict]
    next_cursor: str | None


class RepositoryQueryInterface(ABC):
    @abstractmethod
    def find_entities(
        self,
        predicates: list[FilterPredicate],
        cursor: str | None = None,
        limit: int = 2,
    ) -> QueryPage:
        pass


class NoSqlDocumentDriver:
    def __init__(self, documents: list[dict]) -> None:
        self._docs = documents

    def run_doc_query(self, mongo_filter: dict, skip: int, limit: int) -> list[dict]:
        matched = []
        for doc in self._docs:
            if self._matches(doc, mongo_filter):
                matched.append(doc)
        return matched[skip : skip + limit]

    def _matches(self, doc: dict, flt: dict) -> bool:
        for key, cond in flt.items():
            val = doc.get(key)
            if isinstance(cond, dict):
                if "$gt" in cond and not (val is not None and val > cond["$gt"]):
                    return False
                if "$lt" in cond and not (val is not None and val < cond["$lt"]):
                    return False
                if "$in" in cond and val not in cond["$in"]:
                    return False
            else:
                if val != cond:
                    return False
        return True


class DocumentRepositoryAdapter(RepositoryQueryInterface):
    OP_MAP = {"eq": None, "gt": "$gt", "lt": "$lt", "in": "$in"}

    def __init__(self, driver: NoSqlDocumentDriver) -> None:
        self._driver = driver

    def _to_doc_filter(self, predicates: list[FilterPredicate]) -> dict:
        doc_filter: dict = {}
        for p in predicates:
            mongo_op = self.OP_MAP.get(p.op)
            if mongo_op is None:
                doc_filter[p.field] = p.value
            else:
                doc_filter.setdefault(p.field, {})[mongo_op] = p.value
        return doc_filter

    @staticmethod
    def _flatten_entity(doc: dict) -> dict:
        tags = doc.get("tags", [])
        flattened_tags = ", ".join(str(t) for t in tags) if isinstance(tags, list) else str(tags)
        return {
            "id": doc.get("_id"),
            "category": doc.get("category"),
            "price": doc.get("price"),
            "tags_flat": flattened_tags,
        }

    def find_entities(
        self,
        predicates: list[FilterPredicate],
        cursor: str | None = None,
        limit: int = 2,
    ) -> QueryPage:
        offset = int(cursor) if cursor is not None else 0
        mongo_filter = self._to_doc_filter(predicates)
        raw_batch = self._driver.run_doc_query(mongo_filter, skip=offset, limit=limit + 1)
        has_more = len(raw_batch) > limit
        page_docs = raw_batch[:limit]
        next_cursor = str(offset + limit) if has_more else None
        return QueryPage(
            items=[self._flatten_entity(d) for d in page_docs],
            next_cursor=next_cursor,
        )


if __name__ == "__main__":
    sample_docs = [
        {"_id": "1", "category": "books", "price": 15, "tags": ["fiction", "classic"]},
        {"_id": "2", "category": "books", "price": 25, "tags": ["sci-fi"]},
        {"_id": "3", "category": "books", "price": 40, "tags": ["tech", "python", "ai"]},
    ]
    repo: RepositoryQueryInterface = DocumentRepositoryAdapter(NoSqlDocumentDriver(sample_docs))
    page1 = repo.find_entities([FilterPredicate("category", "eq", "books")], limit=2)
    print("Page 1:", page1)
    if page1.next_cursor:
        print("Page 2:", repo.find_entities([FilterPredicate("category", "eq", "books")], cursor=page1.next_cursor, limit=2))
