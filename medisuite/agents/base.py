from __future__ import annotations

from typing import Any

from medisuite.ai.base import LLMClient, LLMError


class HealthcareAgent:
    name = "healthcare_agent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def enrich(
        self,
        *,
        prompt: str,
        payload: dict[str, Any],
        fallback: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.llm.available:
            return fallback
        try:
            result = self.llm.generate_json(
                [{"role": "user", "content": str(payload)}],
                system_prompt=prompt,
            )
            return {**fallback, **result, "ai_enhanced": True}
        except (LLMError, ValueError, TypeError):
            return fallback
