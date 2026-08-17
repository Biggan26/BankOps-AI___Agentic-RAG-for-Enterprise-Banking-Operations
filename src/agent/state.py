from typing import Dict, Any, List, Optional

class AgentState:
    """Tracks state and trace of actions during a single conversation turn."""
    
    def __init__(self, session_id: str, user_role: str):
        self.session_id: str = session_id
        self.user_role: str = user_role
        self.intent: Optional[str] = None
        self.parameters: Dict[str, Any] = {}
        self.steps: List[Dict[str, Any]] = []
        self.tool_results: Dict[str, Any] = {}
        self.retrieved_chunks: List[Dict[str, Any]] = []
        self.response: Optional[str] = None

    def add_step(self, step_name: str, description: str, details: Optional[Dict[str, Any]] = None):
        """Append an execution step to the trace log."""
        self.steps.append({
            "step": step_name,
            "description": description,
            "details": details or {}
        })

    def to_dict(self) -> Dict[str, Any]:
        """Convert state trace details to dictionary format."""
        return {
            "session_id": self.session_id,
            "user_role": self.user_role,
            "intent": self.intent,
            "parameters": self.parameters,
            "steps": self.steps,
            "tool_results": self.tool_results,
            "response": self.response
        }
