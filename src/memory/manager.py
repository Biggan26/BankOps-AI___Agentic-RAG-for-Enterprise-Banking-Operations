from typing import List, Dict, Any, Optional
from src.memory.short_term import ShortTermMemory
from src.memory.long_term import LongTermMemory

class MemoryManager:
    """Orchestrates short-term session threads and long-term user context summaries."""
    
    def __init__(self):
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory()

    def get_session_history(self, session_id: str) -> List[Dict[str, str]]:
        return self.short_term.get_history(session_id)

    def add_session_message(self, session_id: str, role: str, content: str):
        self.short_term.add_message(session_id, role, content)

    def get_customer_summary(self, customer_id: str) -> str:
        return self.long_term.get_summary(customer_id)

    def save_customer_summary(self, customer_id: str, summary: str):
        self.long_term.update_summary(customer_id, summary)
