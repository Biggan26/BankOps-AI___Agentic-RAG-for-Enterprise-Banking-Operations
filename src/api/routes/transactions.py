from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from src.database.connection import get_db
from src.api.schemas import TransactionResponse
from src.database.repositories import TransactionRepository

router = APIRouter()

@router.get("/transactions/{txn_id}", response_model=TransactionResponse)
def get_transaction_details(txn_id: str, db: Session = Depends(get_db)):
    """Fetch details for a transaction by reference ID."""
    txn = TransactionRepository.get_by_id(db, txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail=f"Transaction '{txn_id}' not found.")
        
    return TransactionResponse(
        id=txn.id,
        account_id=txn.account_id,
        amount=txn.amount,
        transaction_type=txn.transaction_type,
        payment_method=txn.payment_method,
        status=txn.status,
        reversal_status=txn.reversal_status,
        description=txn.description,
        timestamp=txn.timestamp.isoformat() if txn.timestamp else None
    )

@router.get("/transactions/account/{account_id}", response_model=List[TransactionResponse])
def get_account_history(account_id: str, limit: int = 10, db: Session = Depends(get_db)):
    """Fetch recent transaction list for an account number."""
    txns = TransactionRepository.get_by_account_id(db, account_id, limit=limit)
    res = []
    for txn in txns:
        res.append(TransactionResponse(
            id=txn.id,
            account_id=txn.account_id,
            amount=txn.amount,
            transaction_type=txn.transaction_type,
            payment_method=txn.payment_method,
            status=txn.status,
            reversal_status=txn.reversal_status,
            description=txn.description,
            timestamp=txn.timestamp.isoformat() if txn.timestamp else None
        ))
    return res
