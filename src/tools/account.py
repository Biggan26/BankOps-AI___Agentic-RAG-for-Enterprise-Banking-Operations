from sqlalchemy.orm import Session
from src.database.repositories import AccountRepository, AuditRepository

def get_account_status(db: Session, account_id: str) -> dict:
    """Retrieve the type, balance, and operational status of a bank account."""
    account = AccountRepository.get_by_id(db, account_id)
    if not account:
        return {"status": "ERROR", "message": f"Account '{account_id}' not found."}
    return {
        "id": account.id,
        "customer_id": account.customer_id,
        "account_type": account.account_type,
        "balance": account.balance,
        "status": account.status
    }

def freeze_account(db: Session, account_id: str, operator_role: str = "customer_support") -> dict:
    """Freeze an account to restrict debits/credits (Sensitive Action)."""
    account = AccountRepository.get_by_id(db, account_id)
    if not account:
        return {"status": "ERROR", "message": f"Account '{account_id}' not found."}
        
    if account.status == "FROZEN":
        return {"status": "NO_CHANGE", "message": f"Account '{account_id}' is already frozen."}
        
    updated = AccountRepository.update_status(db, account_id, "FROZEN")
    # Log Audit action
    AuditRepository.log_action(
        db=db,
        user_role=operator_role,
        action="FREEZE_ACCOUNT",
        table_name="accounts",
        record_id=account_id,
        details=f"Manual account freeze triggered by {operator_role}."
    )
    
    return {
        "id": updated.id,
        "status": updated.status,
        "message": f"Account '{account_id}' has been successfully frozen."
    }
