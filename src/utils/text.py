import re

class TextUtilities:
    """Helper utilities for basic string cleaning and processing."""
    
    @staticmethod
    def clean_whitespaces(text: str) -> str:
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text).strip()

    @staticmethod
    def truncate_text(text: str, max_chars: int = 100, suffix: str = "...") -> str:
        if not text:
            return ""
        if len(text) <= max_chars:
            return text
        return text[:max_chars].strip() + suffix
