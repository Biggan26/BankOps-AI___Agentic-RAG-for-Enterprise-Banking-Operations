from sqlalchemy.orm import Session
from src.database.repositories import FraudRepository
from src.domain.services import DomainOperationsService

def get_fraud_alert(db: Session, alert_id: str) -> dict:
    """Retrieve details for a specific security/fraud alert."""
    alert = FraudRepository.get_alert_by_id(db, alert_id)
    if not alert:
        return {"status": "ERROR", "message": f"Fraud alert '{alert_id}' not found."}
    return {
        "id": alert.id,
        "transaction_id": alert.transaction_id,
        "customer_id": alert.customer_id,
        "severity": alert.severity,
        "status": alert.status,
        "description": alert.description,
        "detected_at": alert.detected_at.isoformat() if alert.detected_at else None
    }

def escalate_fraud_alert(db: Session, alert_id: str) -> dict:
    """Escalate a fraud alert (if high severity, freezes accounts and creates case)."""
    return DomainOperationsService.process_fraud_alert_escalation(db, alert_id)
