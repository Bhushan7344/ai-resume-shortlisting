from __future__ import annotations

import os

from langchain_core.embeddings import Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings

from resume_capstone.config import Settings, get_settings

_EMBED_CACHE: Embeddings | None = None
_EMBED_CACHE_SIG: tuple[object, ...] | None = None


def get_embedding_model(settings: Settings | None = None) -> Embeddings:
    """Return a process-wide cached embedding instance (avoids reloading HF weights per query)."""

    global _EMBED_CACHE, _EMBED_CACHE_SIG
    s = settings or get_settings()
    sig = (
        s.embedding_provider,
        s.openai_api_key or "",
        s.openai_embedding_model,
        os.getenv(
            "HUGGINGFACE_EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        ),
    )
    if _EMBED_CACHE is not None and _EMBED_CACHE_SIG == sig:
        return _EMBED_CACHE

    if s.embedding_provider == "openai":
        if not s.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY missing but EMBEDDING_PROVIDER=openai. "
                "Set OPENAI_API_KEY or EMBEDDING_PROVIDER=huggingface.",
            )
        model = OpenAIEmbeddings(model=s.openai_embedding_model, api_key=s.openai_api_key)
    else:
        model_name = os.getenv(
            "HUGGINGFACE_EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
        model = HuggingFaceEmbeddings(model_name=model_name)

    _EMBED_CACHE = model
    _EMBED_CACHE_SIG = sig
    return model
