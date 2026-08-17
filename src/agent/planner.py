import re
import logging
from typing import List, Dict, Any, Optional
from src.agent.state import AgentState

logger = logging.getLogger(__name__)

# Compile regex patterns for entity extraction
PATTERNS = {
    "customer_id": re.compile(r'\bC\d+\b', re.IGNORECASE),
    "account_id": re.compile(r'\bA\d+\b', re.IGNORECASE),
    "card_id": re.compile(r'\bCARD\d+\b', re.IGNORECASE),
    "case_id": re.compile(r'\bCASE-\d+\b', re.IGNORECASE),
    "alert_id": re.compile(r'\bFRD-\d+\b', re.IGNORECASE),
}

class AgentPlanner:
    """Detects intent and extracts required parameters (resolving missing ones from history)."""
    
    @staticmethod
    def detect_intent(query: str) -> str:
        q_lower = query.lower()
        
        if "block" in q_lower or "lost" in q_lower or "stolen" in q_lower or "card" in q_lower:
            return "CARD_BLOCK"
        elif "failed" in q_lower or "reversal" in q_lower or "payment" in q_lower or "transaction" in q_lower:
            return "FAILED_TRANSACTION"
        elif "kyc" in q_lower or "expired" in q_lower:
            return "KYC_CHECK"
        elif "complaint" in q_lower or "sla" in q_lower or "pending" in q_lower:
            return "COMPLAINT_ESCALATION"
        elif "fraud" in q_lower or "suspicious" in q_lower or "alert" in q_lower:
            return "FRAUD_ESCALATION"
            
        return "GENERAL"

    @staticmethod
    def extract_parameters(query: str, history: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Extract identifiers from query or fall back to recent conversational context.
        
        Args:
            query: Current user query.
            history: List of past messages in the session.
            
        Returns:
            Dict of parameter mappings.
        """
        params = {}
        
        # 1. Search current query
        for entity, pattern in PATTERNS.items():
            match = pattern.search(query)
            if match:
                params[entity] = match.group(0).upper()
                
        # 2. If parameter missing, search session history (newest to oldest)
        for entity in PATTERNS.keys():
            if entity not in params:
                for msg in reversed(history):
                    match = PATTERNS[entity].search(msg.get("content", ""))
                    if match:
                        params[entity] = match.group(0).upper()
                        logger.info(f"Resolved missing parameter '{entity}' from history: {params[entity]}")
                        break
                        
        return params

    def plan(self, state: AgentState, history: List[Dict[str, str]]):
        """Identify workflow and extract variables, storing updates in agent state."""
        query = state.steps[0]["description"] if state.steps else ""
        
        # Detect Intent
        state.intent = self.detect_intent(query)
        state.add_step("intent_detection", f"Detected workflow intent: {state.intent}")
        
        # Extract params
        state.parameters = self.extract_parameters(query, history)
        state.add_step("parameter_extraction", f"Extracted identifiers: {state.parameters}", details=state.parameters)
