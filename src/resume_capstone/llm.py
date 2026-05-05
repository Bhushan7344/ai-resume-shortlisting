from __future__ import annotations

from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from resume_capstone.config import Settings, get_settings


def get_chat_llm(settings: Settings | None = None) -> BaseChatModel:
    """Local Llama via Ollama (same pattern as rag-assignment)."""
    s = settings or get_settings()
    return ChatOllama(
        base_url=s.ollama_base_url,
        model=s.ollama_model,
        temperature=0.1,
    )
