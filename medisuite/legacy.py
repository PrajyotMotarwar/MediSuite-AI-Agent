from __future__ import annotations

from medisuite.ai import create_llm_client
from medisuite.ai.base import LLMError
from medisuite.config import Settings, settings


class LegacyLLMAdapter:
    """Adapts the platform LLM client to the original LLMInterface contract."""

    def __init__(self, config: Settings = settings) -> None:
        self.client = create_llm_client(config)

    def generate_response(self, conversation_history, specific_prompt=None):
        if not self.client.available:
            return (
                "AI processing is not configured. Set LLM_PROVIDER, LLM_MODEL, "
                "and the selected provider API key in .env."
            )
        try:
            return self.client.generate(
                list(conversation_history),
                system_prompt=specific_prompt or "",
            )
        except LLMError as exc:
            return f"AI provider error: {exc}"
