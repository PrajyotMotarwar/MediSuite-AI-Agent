from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


_load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "MediSuite AI Healthcare Platform")
    environment: str = os.getenv("APP_ENV", "development")
    database_path: Path = Path(
        os.getenv("DATABASE_PATH", str(ROOT_DIR / "data" / "medisuite.db"))
    )
    upload_dir: Path = Path(
        os.getenv("UPLOAD_DIR", str(ROOT_DIR / "data" / "uploads"))
    )
    llm_provider: str = os.getenv("LLM_PROVIDER", "openai").lower()
    llm_model: str = os.getenv("LLM_MODEL", "gpt-5.4")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    llama_api_key: str = os.getenv("LLAMA_API_KEY", "")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    tesseract_cmd: str = os.getenv("TESSERACT_CMD", "")
    poppler_path: str = os.getenv("POPPLER_PATH", "")

    @property
    def provider_api_key(self) -> str:
        keys = {
            "openai": self.openai_api_key,
            "gemini": self.gemini_api_key,
            "anthropic": self.anthropic_api_key,
            "groq": self.groq_api_key,
            "deepseek": self.deepseek_api_key,
            "llama": self.llama_api_key,
            "ollama": "",
        }
        return self.llm_api_key or keys.get(self.llm_provider, "")

    @property
    def llm_available(self) -> bool:
        return self.llm_provider == "ollama" or bool(self.provider_api_key)


settings = Settings()
