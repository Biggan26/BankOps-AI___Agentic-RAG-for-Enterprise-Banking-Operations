import logging
from typing import Optional
from src.llm.base import BaseLLMProvider
from config.settings import settings

logger = logging.getLogger(__name__)

class GroqLLMProvider(BaseLLMProvider):
    """Wrapper for the Groq API client."""
    
    def __init__(self, model_name: str = "llama3-8b-8192"):
        self.model_name = model_name
        self.api_key = settings.GROQ_API_KEY
        self._client = None
        
        if not self.api_key:
            logger.warning("Groq API key is not configured.")

    @property
    def client(self):
        if self._client is None:
            from groq import Groq
            self._client = Groq(api_key=self.api_key)
        return self._client

    def generate_response(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1000
    ) -> str:
        try:
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})
            
            chat_completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            logger.info("Successfully generated response from Groq API.")
            return chat_completion.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error calling Groq API: {e}")
            raise e
