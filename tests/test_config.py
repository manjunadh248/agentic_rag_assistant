from rag_agent.config import Settings


def test_gemini_defaults_use_current_supported_models() -> None:
    settings = Settings(google_api_key="test-key")

    assert settings.model_fast == "gemini-2.5-flash-lite"
    assert settings.model_heavy == "gemini-2.5-flash"
    assert settings.embedding_model == "gemini-embedding-001"
