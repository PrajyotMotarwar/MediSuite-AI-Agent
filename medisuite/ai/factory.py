from __future__ import annotations

from medisuite.ai.base import LLMClient
from medisuite.ai.providers import (
    AnthropicProvider,
    GeminiProvider,
    OllamaProvider,
    OpenAICompatibleProvider,
    OpenAIProvider,
    UnavailableLLMClient,
)
from medisuite.config import Settings, settings


def create_llm_client(config: Settings = settings) -> LLMClient:
    provider = config.llm_provider
    key = config.provider_api_key

    if provider == "ollama":
        return OllamaProvider(
            api_key="local",
            model=config.llm_model,
            base_url=config.ollama_base_url,
        )
    if not key:
        return UnavailableLLMClient(
            f"{provider} is selected but its API key is not configured."
        )
    if provider == "openai":
        return OpenAIProvider(
            api_key=key,
            model=config.llm_model,
            base_url=config.llm_base_url or "https://api.openai.com/v1",
        )
    if provider == "anthropic":
        return AnthropicProvider(
            api_key=key,
            model=config.llm_model,
            base_url=config.llm_base_url or "https://api.anthropic.com/v1",
        )
    if provider == "gemini":
        return GeminiProvider(
            api_key=key,
            model=config.llm_model,
            base_url=config.llm_base_url
            or "https://generativelanguage.googleapis.com/v1beta",
        )

    compatible_urls = {
        "groq": "https://api.groq.com/openai/v1",
        "deepseek": "https://api.deepseek.com/v1",
        "llama": "",
    }
    if provider in compatible_urls:
        base_url = config.llm_base_url or compatible_urls[provider]
        if not base_url:
            return UnavailableLLMClient(
                "Meta Llama requires LLM_BASE_URL for the selected hosting service."
            )
        return OpenAICompatibleProvider(
            api_key=key, model=config.llm_model, base_url=base_url
        )
    return UnavailableLLMClient(f"Unsupported LLM provider: {provider}")
