from typing import List, Dict, Any

class ShortTermMemory:
    """Manages conversational message history for active client sessions."""
    
    def __init__(self, max_history: int = 20):
        self.max_history = max_history
        self.sessions: Dict[str, List[Dict[str, str]]] = {}

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """Retrieve message threads for a session."""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        return self.sessions[session_id]

    def add_message(self, session_id: str, role: str, content: str):
        """Append a new chat message to session logs, maintaining context bounds."""
        history = self.get_history(session_id)
        history.append({"role": role, "content": content})
        # Sliding window pruning
        if len(history) > self.max_history:
            history.pop(0)

    def clear(self, session_id: str):
        """Reset history for a session."""
        if session_id in self.sessions:
            self.sessions[session_id] = []
