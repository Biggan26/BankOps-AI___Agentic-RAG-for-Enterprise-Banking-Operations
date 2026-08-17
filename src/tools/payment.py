from sqlalchemy.orm import Session
from src.domain.services import DomainOperationsService

def check_reversal_status(db: Session, transaction_id: str) -> dict:
    """Evaluate if a failed transaction has breached reversal SLA and needs escalation."""
    return DomainOperationsService.evaluate_and_escalate_failed_transaction(db, transaction_id)
