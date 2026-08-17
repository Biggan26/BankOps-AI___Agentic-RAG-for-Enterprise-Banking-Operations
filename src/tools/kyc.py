from sqlalchemy.orm import Session
from src.domain.services import DomainOperationsService

def get_kyc_status(db: Session, customer_id: str) -> dict:
    """Retrieve the customer's KYC verification status and list any missing or expired documents."""
    return DomainOperationsService.process_kyc_status_check(db, customer_id)
