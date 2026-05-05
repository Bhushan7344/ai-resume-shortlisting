from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


@runtime_checkable
class VectorStoreRepository(Protocol):
    """Thin abstraction over vector persistence for swaps/tests."""

    def add_documents(self, docs: list[Document]) -> list[str]:
        ...

    def similarity_search(
        self,
        query: str,
        k: int = 6,
        filter_: dict[str, Any] | None = None,
    ) -> list[Document]:
        ...


class ChromaVectorStore(VectorStoreRepository):
    def __init__(
        self,
        persist_dir: Path,
        embeddings: Embeddings,
        collection_name: str,
    ) -> None:
        persist_dir.mkdir(parents=True, exist_ok=True)
        self._persist_dir = persist_dir
        self._embeddings = embeddings
        self._collection_name = collection_name
        self._client = Chroma(
            persist_directory=str(persist_dir),
            embedding_function=self._embeddings,
            collection_name=collection_name,
        )

    def add_documents(self, docs: list[Document]) -> list[str]:
        return self._client.add_documents(docs)

    def similarity_search(
        self,
        query: str,
        k: int = 6,
        filter_: dict[str, Any] | None = None,
    ) -> list[Document]:
        return self._client.similarity_search(query, k=k, filter=filter_)

    def as_retriever(self, k: int = 6):  # type: ignore[no-untyped-def]
        return self._client.as_retriever(search_kwargs={"k": k})
