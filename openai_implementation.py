from llm_interface import LLMInterface
from medisuite.ai.providers import OpenAIProvider

class OpenAIImplementation(LLMInterface):
    def __init__(self, api_key, model="gpt-5.4", base_url="https://api.openai.com/v1"):
        self.client = OpenAIProvider(
            api_key=api_key,
            model=model,
            base_url=base_url,
        )

    def generate_response(self, conversation_history, specific_prompt=None):
        try:
            return self.client.generate(
                list(conversation_history),
                system_prompt=specific_prompt or "",
            )
        except Exception as e:
            return f"Error: {str(e)}"
