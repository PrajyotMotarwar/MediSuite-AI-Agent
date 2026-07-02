from __future__ import annotations

from typing import Any

import httpx

from medisuite.ai.base import LLMClient, LLMError


class UnavailableLLMClient(LLMClient):
    def __init__(self, reason: str = "No LLM credential is configured.") -> None:
        self.reason = reason

    @property
    def available(self) -> bool:
        return False

    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        raise LLMError(self.reason)


class HTTPProvider(LLMClient):
    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        base_url: str,
        timeout: float = 60,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def _post(
        self, path: str, payload: dict[str, Any], headers: dict[str, str]
    ) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    f"{self.base_url}{path}", json=payload, headers=headers
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as exc:
            raise LLMError(f"Provider request failed: {exc}") from exc


class OpenAIProvider(HTTPProvider):
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        input_messages = []
        if system_prompt:
            input_messages.append({"role": "system", "content": system_prompt})
        input_messages.extend(messages)
        data = self._post(
            "/responses",
            {
                "model": self.model,
                "input": input_messages,
            },
            {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        if data.get("output_text"):
            return str(data["output_text"]).strip()
        for item in data.get("output", []):
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    return str(content.get("text", "")).strip()
        raise LLMError("OpenAI returned no text output.")


class OpenAICompatibleProvider(HTTPProvider):
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        provider_messages = list(messages)
        if system_prompt:
            provider_messages.insert(0, {"role": "system", "content": system_prompt})
        data = self._post(
            "/chat/completions",
            {
                "model": self.model,
                "messages": provider_messages,
                "temperature": temperature,
            },
            {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError("Provider returned an unexpected response.") from exc


class AnthropicProvider(HTTPProvider):
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        data = self._post(
            "/messages",
            {
                "model": self.model,
                "system": system_prompt,
                "messages": [
                    message for message in messages if message["role"] != "system"
                ],
                "max_tokens": 1500,
                "temperature": temperature,
            },
            {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
        )
        try:
            return "".join(
                item.get("text", "") for item in data["content"] if item["type"] == "text"
            ).strip()
        except (KeyError, TypeError) as exc:
            raise LLMError("Anthropic returned an unexpected response.") from exc


class GeminiProvider(HTTPProvider):
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        text = "\n".join(
            f"{message['role']}: {message['content']}" for message in messages
        )
        data = self._post(
            f"/models/{self.model}:generateContent?key={self.api_key}",
            {
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": text}]}],
                "generationConfig": {"temperature": temperature},
            },
            {"Content-Type": "application/json"},
        )
        try:
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError("Gemini returned an unexpected response.") from exc


class OllamaProvider(HTTPProvider):
    @property
    def available(self) -> bool:
        return True

    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:
        provider_messages = list(messages)
        if system_prompt:
            provider_messages.insert(0, {"role": "system", "content": system_prompt})
        data = self._post(
            "/api/chat",
            {
                "model": self.model,
                "messages": provider_messages,
                "stream": False,
                "options": {"temperature": temperature},
            },
            {"Content-Type": "application/json"},
        )
        try:
            return str(data["message"]["content"]).strip()
        except (KeyError, TypeError) as exc:
            raise LLMError("Ollama returned an unexpected response.") from exc
