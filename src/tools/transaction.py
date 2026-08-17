from sqlalchemy.orm import Session
from src.database.repositories import TransactionRepository

def get_transaction(db: Session, txn_id: str) -> dict:
    """Retrieve details for a specific transaction."""
    txn = TransactionRepository.get_by_id(db, txn_id)
    if not txn:
        return {"status": "ERROR", "message": f"Transaction '{txn_id}' not found."}
    return {
        "id": txn.id,
        "account_id": txn.account_id,
        "amount": txn.amount,
        "transaction_type": txn.transaction_type,
        "payment_method": txn.payment_method,
        "status": txn.status,
        "reversal_status": txn.reversal_status,
        "description": txn.description,
        "timestamp": txn.timestamp.isoformat() if txn.timestamp else None
    }

def get_transaction_history(db: Session, account_id: str, limit: int = 10) -> dict:
    """Query recent transactions associated with a bank account."""
    txns = TransactionRepository.get_by_account_id(db, account_id, limit=limit)
    history = []
    for t in txns:
        history.append({
            "id": t.id,
            "amount": t.amount,
            "type": t.transaction_type,
            "method": t.payment_method,
            "status": t.status,
            "timestamp": t.timestamp.isoformat() if t.timestamp else None
        })
    return {"account_id": account_id, "transactions": history}
