import re
from typing import Dict, Any

class QueryProcessor:
    """Pre-processes input queries for retrieval and RAG execution."""
    
    @staticmethod
    def process(query: str) -> str:
        """Clean and normalize query string."""
        if not query:
            return ""
        # Remove extra whitespace
        query = re.sub(r'\s+', ' ', query).strip()
        return query
