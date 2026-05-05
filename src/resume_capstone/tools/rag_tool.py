from __future__ import annotations

from resume_capstone.config import Settings, get_settings
from resume_capstone.rag.pipeline import retrieve_top_k
from resume_capstone.schemas.tools_io import RAGRetrieveChunk, RAGRetrieveOutput


def run_retrieval_tool(
    query: str,
    top_k: int,
    settings: Settings | None = None,
    filter_: dict | None = None,
) -> RAGRetrieveOutput:
    docs = retrieve_top_k(query, k=top_k, settings=settings, filter_=filter_)
    chunks = []
    for d in docs:
        meta = d.metadata or {}
        doc_id = str(meta.get("doc_id") or meta.get("source_path") or "unknown")
        score = meta.get("score")
        chunks.append(
            RAGRetrieveChunk(
                doc_id=doc_id,
                snippet=d.page_content[:2200],
                score=float(score) if score is not None else None,
                metadata={
                    str(k): (str(v) if v is not None else None)
                    for k, v in meta.items()
                    if isinstance(k, str)
                },
            )
        )
    return RAGRetrieveOutput(query=query, chunks=chunks)


def retrieval_or_err(
    query: str,
    top_k: int,
    settings: Settings | None = None,
    filter_: dict | None = None,
) -> tuple[RAGRetrieveOutput, str | None]:
    s = settings or get_settings()
    try:
        out = run_retrieval_tool(query, top_k=top_k, settings=s, filter_=filter_)
        if not out.chunks:
            return out, "No chunks retrieved; run `resume-capstone ingest`."
        return out, None
    except Exception as exc:  # noqa: BLE001
        return RAGRetrieveOutput(query=query, chunks=[]), repr(exc)


def retrieval_wrapper_for_tool_execute(
    args: dict,
    settings: Settings | None = None,
) -> RAGRetrieveOutput:
    query = str(args["query"])
    top_k = int(args.get("top_k", 6))
    out, err = retrieval_or_err(query, top_k, settings=settings)
    if err:
        raise RuntimeError(err)
    return out
