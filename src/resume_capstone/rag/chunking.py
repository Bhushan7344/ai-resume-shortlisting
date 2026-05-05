from __future__ import annotations

from enum import Enum
from typing import Literal

from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter

ChunkStrategyName = Literal["fixed", "recursive"]


class ChunkStrategy(str, Enum):
    FIXED = "fixed"
    RECURSIVE = "recursive"


def split_documents(
    docs: list[Document],
    strategy: ChunkStrategyName | ChunkStrategy = ChunkStrategy.RECURSIVE,
    chunk_size: int = 900,
    chunk_overlap: int = 120,
) -> list[Document]:
    """Chunk loaded documents using fixed-size or recursive semantic-ish splitting."""

    strat = ChunkStrategy(strategy) if isinstance(strategy, str) else strategy
    if strat == ChunkStrategy.FIXED:
        splitter = CharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separator="\n\n",
        )
    else:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    return splitter.split_documents(docs)
