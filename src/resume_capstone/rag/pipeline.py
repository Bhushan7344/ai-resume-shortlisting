from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document

from resume_capstone.config import Settings, get_settings
from resume_capstone.rag.chunking import ChunkStrategyName, split_documents
from resume_capstone.rag.embeddings_factory import get_embedding_model
from resume_capstone.rag.ingest import load_data_raw_folder
from resume_capstone.rag.store import ChromaVectorStore, VectorStoreRepository


def build_store_from_documents(
    docs: list[Document],
    settings: Settings | None = None,
    chunk_strategy: ChunkStrategyName = "recursive",
    clear_existing: bool = False,
) -> VectorStoreRepository:
    s = settings or get_settings()
    embeddings = get_embedding_model(s)
    if clear_existing:
        import shutil

        chroma_dir = Path(s.chroma_persist_dir)
        if chroma_dir.exists():
            shutil.rmtree(chroma_dir)

    chunked = split_documents(docs, strategy=chunk_strategy)
    store = ChromaVectorStore(
        persist_dir=Path(s.chroma_persist_dir),
        embeddings=embeddings,
        collection_name=s.rag_collection_name,
    )
    if chunked:
        store.add_documents(chunked)
    return store


def ingest_default_data_folder(
    root: Path = Path("data/raw"),
    settings: Settings | None = None,
    chunk_strategy: ChunkStrategyName = "recursive",
    clear_existing: bool = False,
) -> tuple[int, VectorStoreRepository]:
    docs = load_data_raw_folder(root)
    store = build_store_from_documents(
        docs,
        settings=settings,
        chunk_strategy=chunk_strategy,
        clear_existing=clear_existing,
    )
    return len(docs), store


def retrieve_top_k(
    query: str,
    k: int,
    settings: Settings | None = None,
    filter_: dict | None = None,
) -> list[Document]:
    s = settings or get_settings()
    embeddings = get_embedding_model(s)
    store = ChromaVectorStore(
        persist_dir=Path(s.chroma_persist_dir),
        embeddings=embeddings,
        collection_name=s.rag_collection_name,
    )
    return store.similarity_search(query, k=k, filter_=filter_)
