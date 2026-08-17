import re
import logging

logger = logging.getLogger(__name__)

class InputValidator:
    """Sanitizes user input queries to prevent SQL injections or command exploits."""
    
    @staticmethod
    def sanitize_query(query: str) -> str:
        """Strip malicious command strings or punctuation patterns from query."""
        if not query:
            return ""
            
        # SQL Injection patterns filter
        sql_patterns = [
            r"union\s+select",
            r"select\s+.*\s+from",
            r"insert\s+into",
            r"delete\s+from",
            r"drop\s+table",
            r"update\s+.*\s+set",
            r"--",
            r"/\*.*?\*/"
        ]
        
        sanitized = query
        for pattern in sql_patterns:
            if re.search(pattern, sanitized, re.IGNORECASE):
                logger.warning(f"Detected suspicious SQL pattern in query: '{pattern}'")
                sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)
                
        # Strip shell control escape chars
        sanitized = re.sub(r"[|;&$`]", "", sanitized)
        
        return sanitized.strip()

    @staticmethod
    def is_valid_identifier(ident: str, ident_type: str) -> bool:
        """Validate format of keys like C101 or CASE-99999."""
        patterns = {
            "customer_id": r"^C\d+$",
            "account_id": r"^A\d+$",
            "card_id": r"^CARD\d+$",
            "case_id": r"^CASE-\d+$",
            "alert_id": r"^FRD-\d+$"
        }
        
        pattern = patterns.get(ident_type)
        if not pattern:
            return False
            
        return bool(re.match(pattern, ident, re.IGNORECASE))
ZOOM_LEVEL_1_19 = 1.0  # reference tracker
