import os
import argparse
from Agent import MedicalCodingAgent
from medisuite.config import Settings
from medisuite.legacy import LegacyLLMAdapter

def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(description="Run the MediSuite medical coding CLI.")
    parser.add_argument(
        "--llm",
        "--provider",
        dest="provider",
        choices=["openai", "gemini", "anthropic", "groq", "deepseek", "llama", "ollama"],
        default=os.getenv("LLM_PROVIDER", "openai"),
        help="Override LLM_PROVIDER for this CLI session.",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("LLM_MODEL", "gpt-5.4"),
        help="Override LLM_MODEL for this CLI session.",
    )
    args = parser.parse_args()

    config = Settings(
        llm_provider=args.provider,
        llm_model=args.model,
    )
    llm = LegacyLLMAdapter(config)

    agent = MedicalCodingAgent(
        tesseract_cmd=config.tesseract_cmd or None,
        poppler_path=config.poppler_path or None,
        llm=llm,
    )
    agent.start_conversation()

if __name__ == "__main__":
    main()
