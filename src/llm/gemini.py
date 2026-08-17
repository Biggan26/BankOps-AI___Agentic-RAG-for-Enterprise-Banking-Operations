import logging
from typing import Optional
from src.llm.base import BaseLLMProvider
from config.settings import settings

logger = logging.getLogger(__name__)

class GeminiLLMProvider(BaseLLMProvider):
    """Wrapper for the Google Gemini API client."""
    
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        self.model_name = model_name
        self.api_key = settings.GEMINI_API_KEY
        self._model = None
        
        if not self.api_key:
            logger.warning("Gemini API key is not configured.")

    @property
    def model(self):
        if self._model is None:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._model = genai.GenerativeModel(self.model_name)
        return self._model

    def generate_response(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1000
    ) -> str:
        try:
            import google.generativeai as genai
            
            # Configure request parameters
            config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens
            )
            
            # Reconstruct model if system instruction needs to be injected
            if system_instruction:
                model = genai.GenerativeModel(
                    model_name=self.model_name,
                    system_instruction=system_instruction
                )
            else:
                model = self.model
                
            response = model.generate_content(
                prompt,
                generation_config=config
            )
            logger.info("Successfully generated response from Gemini API.")
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}")
            raise e
