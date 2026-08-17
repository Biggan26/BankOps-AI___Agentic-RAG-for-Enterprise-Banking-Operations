import logging
from typing import Dict

logger = logging.getLogger(__name__)

class LongTermMemory:
    """Stores key operational context summaries for long-term user profile recall."""
    
    def __init__(self):
        # Maps customer_id -> summary details (such as pending card replacements or open complaints)
        self.summaries: Dict[str, str] = {}

    def get_summary(self, customer_id: str) -> str:
        """Fetch summary of key previous operations notes for a customer."""
        return self.summaries.get(customer_id, "")

    def update_summary(self, customer_id: str, summary: str):
        """Store/Append summary highlights for a customer."""
        self.summaries[customer_id] = summary
        logger.info(f"Updated long-term operational summary for: {customer_id}")
