from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseLLMProvider(ABC):
    """Abstract base class for all language model providers."""
    
    @abstractmethod
    def generate_response(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1000
    ) -> str:
        """
        Generate a text completion response.
        
        Args:
            prompt: User-provided prompt text.
            system_instruction: Guidelines/instructions injected to the system role.
            temperature: Sampling temperature.
            max_tokens: Limit on generated tokens.
            
        Returns:
            The raw completed string response.
        """
        pass
