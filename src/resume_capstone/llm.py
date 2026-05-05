from __future__ import annotations

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from resume_capstone.config import Settings, get_settings


def get_chat_llm(settings: Settings | None = None) -> BaseChatModel:
    s = settings or get_settings()
    if not s.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is required for chat completions. Set it in your environment or .env file.",
        )
    return ChatOpenAI(
        model=s.openai_chat_model,
        temperature=0.0,
        api_key=s.openai_api_key,
    )
