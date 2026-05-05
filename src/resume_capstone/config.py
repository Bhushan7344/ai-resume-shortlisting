from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()


def _resolve_embedding_provider() -> Literal["openai", "huggingface"]:
    raw = os.getenv("EMBEDDING_PROVIDER")
    if raw in ("openai", "huggingface"):
        return raw  # type: ignore[return-value]
    return "huggingface" if not os.getenv("OPENAI_API_KEY") else "openai"


class Settings(BaseModel):
    openai_api_key: str | None = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    ollama_base_url: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
    )
    ollama_model: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3.2"),
    )
    openai_embedding_model: str = Field(
        default_factory=lambda: os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
    )
    chroma_persist_dir: Path = Field(
        default_factory=lambda: Path(os.getenv("CHROMA_PERSIST_DIR", "data/chroma")),
    )
    ats_db_path: Path = Field(
        default_factory=lambda: Path(os.getenv("ATS_DB_PATH", "data/ats/ats.sqlite3")),
    )
    embedding_provider: Literal["openai", "huggingface"] = Field(
        default_factory=lambda: _resolve_embedding_provider(),
    )
    rag_collection_name: str = Field(
        default_factory=lambda: os.getenv("CHROMA_COLLECTION", "resume_kb"),
    )


def get_settings() -> Settings:
    return Settings()
