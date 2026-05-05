from __future__ import annotations

from langchain_core.documents import Document

from resume_capstone.rag.chunking import ChunkStrategy, split_documents


def test_split_fixed_vs_recursive_differs() -> None:
    long_text = "Section A\n\n" + ("word " * 400) + "\n\nSection B\n\n" + ("other " * 400)
    doc = [Document(page_content=long_text, metadata={"doc_id": "doc1"})]
    fixed = split_documents(doc, strategy=ChunkStrategy.FIXED, chunk_size=200, chunk_overlap=20)
    recursive = split_documents(doc, strategy=ChunkStrategy.RECURSIVE, chunk_size=200, chunk_overlap=20)
    assert len(fixed) > 2
    assert len(recursive) > 2
