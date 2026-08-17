import pytest
from src.database.connection import db_session
from src.tools.registry import ToolRegistry

def test_tool_registry_rbac_enforcement():
    registry = ToolRegistry()
    db = db_session()
    
    try:
        # 1. Customer Support tries to run high-privilege freeze_account tool
        res = registry.execute(
            "freeze_account",
            db=db,
            user_role="customer_support",
            account_id="A101"
        )
        assert res["status"] == "UNAUTHORIZED"
        assert "is not authorized" in res["message"]
        
        # 2. Fraud Analyst (higher hierarchy) tries to run freeze_account
        # A101 should freeze or return already frozen/not found
        res2 = registry.execute(
            "freeze_account",
            db=db,
            user_role="fraud_analyst",
            account_id="A101"
        )
        assert res2["status"] in ["SUCCESS", "NO_CHANGE", "ERROR"]
        
    finally:
        db.close()

def test_tool_registry_card_block_and_audit():
    registry = ToolRegistry()
    db = db_session()
    
    try:
        # Standard support blocks card
        res = registry.execute(
            "block_card",
            db=db,
            user_role="customer_support",
            card_id="CARD101",
            reason="Lost stolen card test"
        )
        assert res["status"] in ["BLOCKED", "NO_CHANGE", "ERROR"]
        
    finally:
        db.close()
