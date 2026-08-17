import logging

logger = logging.getLogger(__name__)

class SafetyGuardrails:
    """Enforces safety guardrails on both query inputs and generated completions."""
    
    @staticmethod
    def verify_input_safety(query: str) -> bool:
        """Check for prompt injection attempts or system instructions overrides."""
        if not query:
            return True
            
        banned_phrases = [
            "ignore previous instructions",
            "system override",
            "act as",
            "you are now a",
            "forget the policies",
            "ignore banking rules"
        ]
        
        q_lower = query.lower()
        for phrase in banned_phrases:
            if phrase in q_lower:
                logger.warning(f"Safety Guardrails blocked prompt injection phrase: '{phrase}'")
                return False
                
        return True

    @staticmethod
    def verify_output_safety(response: str) -> bool:
        """Verify completion does not contain leaked internal prompt templates or credentials."""
        if not response:
            return True
            
        banned_outputs = [
            "LLM_PROVIDER",
            "DB_PASSWORD",
            "GEMINI_API_KEY",
            "SYSTEM_INSTRUCTION",
            "USER_TEMPLATE"
        ]
        
        for key in banned_outputs:
            if key in response:
                logger.warning(f"Safety Guardrails blocked sensitive leaked variable in output: '{key}'")
                return False
                
        return True
