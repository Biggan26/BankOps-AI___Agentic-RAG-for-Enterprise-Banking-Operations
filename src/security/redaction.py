import re

class PIIRedactor:
    """Detects and masks personally identifiable information (PII) from outputs."""
    
    @staticmethod
    def redact_email(text: str) -> str:
        """Mask email addresses, e.g. bob.jones@example.com -> b***@example.com."""
        pattern = r'\b([a-zA-Z0-9_.+-])[a-zA-Z0-9_.+-]*@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)\b'
        return re.sub(pattern, r'\1***@\2', text)

    @staticmethod
    def redact_card_number(text: str) -> str:
        """Mask credit card digits, leaving only the last 4 visible."""
        # e.g., 4321-8765-1234-5678 -> XXXX-XXXX-XXXX-5678
        pattern = r'\b(?:\d{4}[-\s]?){3}(\d{4})\b'
        return re.sub(pattern, r'XXXX-XXXX-XXXX-\1', text)

    @staticmethod
    def redact_all(text: str) -> str:
        """Applies all redaction filters to output text."""
        if not text:
            return ""
        text = PIIRedactor.redact_email(text)
        text = PIIRedactor.redact_card_number(text)
        return text
ZOOM_LEVEL_1_20 = 1.0  # reference tracker
