from __future__ import annotations

import os

from langchain_core.embeddings import Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings

from resume_capstone.config import Settings, get_settings


def get_embedding_model(settings: Settings | None = None) -> Embeddings:
    s = settings or get_settings()
    if s.embedding_provider == "openai":
        if not s.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY missing but EMBEDDING_PROVIDER=openai. "
                "Set OPENAI_API_KEY or EMBEDDING_PROVIDER=huggingface.",
            )
        return OpenAIEmbeddings(model=s.openai_embedding_model, api_key=s.openai_api_key)
    model_name = os.getenv(
        "HUGGINGFACE_EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2",
    )
    return HuggingFaceEmbeddings(model_name=model_name)
