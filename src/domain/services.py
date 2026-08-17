import logging
import datetime
from sqlalchemy.orm import Session
from src.database.repositories import (
    CustomerRepository, AccountRepository, CardRepository,
    TransactionRepository, CaseRepository, FraudRepository, AuditRepository
)
from src.domain.rules import BankingBusinessRules

logger = logging.getLogger(__name__)

class DomainOperationsService:
    """Coordinates business rules and database repositories for operations workflow."""
    
    @staticmethod
    def process_kyc_status_check(db: Session, customer_id: str) -> dict:
        customer = CustomerRepository.get_by_id(db, customer_id)
        if not customer:
            return {"status": "ERROR", "message": f"Customer '{customer_id}' not found."}
            
        kyc = CustomerRepository.get_kyc_record(db, customer_id)
        missing_docs = BankingBusinessRules.get_kyc_missing_documents(
            customer.kyc_status,
            kyc.document_number if kyc else None
        )
        
        return {
            "customer_id": customer_id,
            "name": customer.name,
            "kyc_status": customer.kyc_status,
            "document_type": kyc.document_type if kyc else "NONE",
            "missing_documents": missing_docs,
            "action_required": "RE_KYC_SUBMISSION" if customer.kyc_status in ["EXPIRED", "REJECTED"] else "NONE"
        }

    @staticmethod
    def evaluate_and_escalate_failed_transaction(db: Session, txn_id: str) -> dict:
        txn = TransactionRepository.get_by_id(db, txn_id)
        if not txn:
            return {"status": "ERROR", "message": f"Transaction '{txn_id}' not found."}
            
        is_eligible = BankingBusinessRules.is_reversal_eligible(txn.status, txn.reversal_status)
        
        if txn.status == "FAILED" and is_eligible:
            # Check if transaction occurred > 48 hours ago
            # For testing, we calculate time difference
            time_since_txn = datetime.datetime.utcnow() - txn.timestamp
            hours_elapsed = time_since_txn.total_seconds() / 3600.0
            
            if hours_elapsed >= 48:
                # SLA breached, escalate!
                account = AccountRepository.get_by_id(db, txn.account_id)
                # Create case
                case = CaseRepository.create_case(
                    db=db,
                    customer_id=account.customer_id,
                    title="Failed Transaction Reversal SLA Breach",
                    description=f"Transaction {txn_id} failed but debited. Breached 48h SLA. Manual refund required.",
                    category="TRANSACTION",
                    priority="HIGH",
                    assigned_role="payments_operator"
                )
                
                # Update reversal status to PENDING (already is, or escalate)
                return {
                    "status": "ESCALATED",
                    "message": "Transaction reversal has breached the 48-hour SLA. A support case has been opened.",
                    "case_id": case.id,
                    "assigned_role": "payments_operator"
                }
            else:
                return {
                    "status": "PENDING_AUTO_REVERSAL",
                    "message": f"Transaction is under the 48-hour SLA. Auto-reversal is active and will resolve by {txn.timestamp + datetime.timedelta(hours=48)} UTC."
                }
                
        return {"status": "NO_ACTION", "message": "Transaction does not qualify for reversal escalation."}

    @staticmethod
    def check_and_escalate_case_sla(db: Session, case_id: str) -> dict:
        case = CaseRepository.get_by_id(db, case_id)
        if not case:
            return {"status": "ERROR", "message": f"Case '{case_id}' not found."}
            
        # Calculate if SLA breached (threshold 72 hours)
        is_breached = BankingBusinessRules.is_sla_breached(case.created_at, hours_threshold=72)
        
        if is_breached and case.status != "ESCALATED":
            # Escalate case
            updated_case = CaseRepository.update_case(
                db=db,
                case_id=case_id,
                status="ESCALATED",
                priority="HIGH",
                assigned_role="operations_manager"
            )
            return {
                "status": "ESCALATED",
                "case_id": case_id,
                "old_status": case.status,
                "new_status": updated_case.status,
                "assigned_role": updated_case.assigned_role,
                "message": "SLA breach detected. Case successfully escalated to operations_manager."
            }
            
        return {
            "status": "NO_ACTION",
            "case_id": case_id,
            "current_status": case.status,
            "message": "Case is within SLA or already escalated."
        }

    @staticmethod
    def process_fraud_alert_escalation(db: Session, alert_id: str) -> dict:
        alert = FraudRepository.get_alert_by_id(db, alert_id)
        if not alert:
            return {"status": "ERROR", "message": f"Fraud alert '{alert_id}' not found."}
            
        txn = TransactionRepository.get_by_id(db, alert.transaction_id)
        
        # Evaluate severity
        severity = BankingBusinessRules.evaluate_fraud_severity(
            amount=txn.amount if txn else 0.0,
            is_unrecognized_device=True  # Assumed true for suspicious alerts
        )
        
        if severity == "HIGH":
            # Freeze customer account
            accounts = AccountRepository.get_by_customer_id(db, alert.customer_id)
            frozen_accounts = []
            for acc in accounts:
                if acc.status != "FROZEN":
                    AccountRepository.update_status(db, acc.id, "FROZEN")
                    frozen_accounts.append(acc.id)
                    # Audit Log block
                    AuditRepository.log_action(
                        db=db,
                        user_role="fraud_analyst",
                        action="FREEZE_ACCOUNT",
                        table_name="accounts",
                        record_id=acc.id,
                        details=f"Frozen due to High Severity Fraud Alert {alert_id}"
                    )
            
            # Create Case
            case = CaseRepository.create_case(
                db=db,
                customer_id=alert.customer_id,
                title=f"High Severity Fraud Alert - Investigation Required",
                description=f"High severity fraud alert {alert_id} triggered. Accounts {frozen_accounts} frozen.",
                category="FRAUD",
                priority="CRITICAL",
                assigned_role="fraud_analyst"
            )
            
            # Update alert status
            FraudRepository.update_alert_status(db, alert_id, "INVESTIGATING")
            
            return {
                "status": "ACTION_TAKEN",
                "severity": severity,
                "frozen_accounts": frozen_accounts,
                "case_id": case.id,
                "assigned_role": "fraud_analyst"
            }
            
        return {"status": "NO_ACTION", "severity": severity, "message": "Low/Medium severity alerts do not trigger account freeze."}
ZOOM_LEVEL_1_1 = 1.0  # reference tracker
