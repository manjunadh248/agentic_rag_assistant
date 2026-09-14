"""ChatGoogleGenerativeAI factories for Gemini models."""

from __future__ import annotations

from langchain_google_genai import ChatGoogleGenerativeAI

from rag_agent.config import settings


def chat_model(model: str, *, streaming: bool = True) -> ChatGoogleGenerativeAI:
    """Create a Gemini chat model using the configured application key."""
    return ChatGoogleGenerativeAI(
        model=model,
        streaming=streaming,
        google_api_key=settings.google_api_key,
    )


def fast_model(*, streaming: bool = True) -> ChatGoogleGenerativeAI:
    """Small, cheap model for routine steps."""
    return chat_model(settings.model_fast, streaming=streaming)


def heavy_model(*, streaming: bool = True) -> ChatGoogleGenerativeAI:
    """Capable reasoning model for planning + answer synthesis."""
    return chat_model(settings.model_heavy, streaming=streaming)
