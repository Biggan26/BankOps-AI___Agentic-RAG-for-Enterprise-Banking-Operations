import pytest
from src.database.connection import db_session
from src.agent.loop import AgentOrchestrator

def test_agent_orchestrator_multi_turn_flow():
    orchestrator = AgentOrchestrator()
    db = db_session()
    
    session_id = "INTEG-TEST-1"
    
    try:
        # Turn 1: Establish customer identity context
        res1 = orchestrator.run(
            query="Help me check on customer C102 profile status.",
            session_id=session_id,
            db=db,
            user_role="customer_support"
        )
        assert res1["intent"] == "KYC_CHECK"
        assert res1["parameters"].get("customer_id") == "C102"
        
        # Turn 2: Request card block without explicit customer ID (resolved from memory!)
        res2 = orchestrator.run(
            query="Block their debit card please.",
            session_id=session_id,
            db=db,
            user_role="customer_support"
        )
        # Should resolve C102 from memory and block card!
        assert res2["intent"] == "CARD_BLOCK"
        assert res2["parameters"].get("customer_id") == "C102"
        assert "block_card" in res2["tool_results"]
        
    finally:
        db.close()
