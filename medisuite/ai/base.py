from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any


class LLMError(RuntimeError):
    """Raised when a configured model provider cannot complete a request."""


class LLMClient(ABC):
    @property
    @abstractmethod
    def available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        raise NotImplementedError

    def generate_json(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str,
        temperature: float = 0.1,
    ) -> dict[str, Any]:
        response = self.generate(
            messages,
            system_prompt=system_prompt
            + "\nReturn only valid JSON. Do not wrap it in Markdown.",
            temperature=temperature,
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if not match:
                raise LLMError("The model did not return valid JSON.")
            return json.loads(match.group(0))
