import datetime
from typing import Dict, Any, Optional

class BankingBusinessRules:
    """Encapsulates deterministic business rules for banking operations."""
    
    @staticmethod
    def is_sla_breached(created_at: datetime.datetime, hours_threshold: int = 72) -> bool:
        """Evaluate if a case or complaint has breached the SLA hours threshold."""
        now = datetime.datetime.utcnow()
        delta = now - created_at
        total_hours = delta.total_seconds() / 3600.0
        return total_hours >= hours_threshold

    @staticmethod
    def is_reversal_eligible(transaction_status: str, reversal_status: str) -> bool:
        """Determines if a failed payment is eligible for automatic reversal."""
        # Transaction must have failed, and reversal must be pending
        return transaction_status.upper() == "FAILED" and reversal_status.upper() == "PENDING"

    @staticmethod
    def get_kyc_missing_documents(kyc_status: str, doc_number: Optional[str]) -> list:
        """Check what papers are missing based on status and doc validation."""
        missing = []
        if kyc_status.upper() in ["EXPIRED", "PENDING"]:
            if not doc_number:
                missing.append("Proof of Identity")
            missing.append("Proof of Address (Utility Bill < 3 months old)")
        return missing

    @staticmethod
    def evaluate_fraud_severity(amount: float, is_unrecognized_device: bool) -> str:
        """Determine severity rank for suspicious alerts."""
        if amount >= 100000.0 or (amount > 10000.0 and is_unrecognized_device):
            return "HIGH"
        elif amount >= 5000.0:
            return "MEDIUM"
        return "LOW"
