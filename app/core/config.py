from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    app_name: str = "LangGraph Product Description Agent API"
    app_version: str = "1.0.0"

    # OpenRouter / LLM configuration
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4o-mini"
    llm_temperature: float = 0.4
    llm_max_tokens: int = 500

    # LangSmith tracing configuration
    langsmith_api_key: str = ""
    langsmith_tracing: bool = True
    langsmith_project: str = "langgraph-product-agent-api"
    langsmith_endpoint: str = "https://api.smith.langchain.com"

    # Workflow loop configuration
    quality_threshold: int = 6
    max_improvement_iterations: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
