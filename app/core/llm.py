import logging
import os
from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)


def configure_langsmith(settings: Settings) -> bool:
    """Configure LangSmith tracing environment variables if an API key is provided."""
    if settings.langsmith_tracing and settings.langsmith_api_key:
        os.environ["LANGSMITH_TRACING"] = "true"
        os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key
        os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project
        os.environ["LANGSMITH_ENDPOINT"] = settings.langsmith_endpoint
        logger.info("LangSmith tracing enabled for project '%s'", settings.langsmith_project)
        return True

    os.environ["LANGSMITH_TRACING"] = "false"
    logger.info("LangSmith tracing disabled (set LANGSMITH_API_KEY and LANGSMITH_TRACING=true to enable)")
    return False


@lru_cache
def get_llm() -> ChatOpenAI:
    """Create a cached ChatOpenAI client configured for OpenRouter."""
    settings = get_settings()
    if not settings.openrouter_api_key:
        raise ValueError(
            "OPENROUTER_API_KEY is not set. Please set it in your .env file or environment."
        )

    return ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        openai_api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
    )
