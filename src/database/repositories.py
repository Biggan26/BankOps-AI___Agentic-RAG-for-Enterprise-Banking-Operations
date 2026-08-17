import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models import (
    Customer, Account, Card, Transaction, Beneficiary,
    KYCRecord, Loan, Case, Complaint, FraudAlert, AuditLog
)

class CustomerRepository:
    @staticmethod
    def get_by_id(db: Session, customer_id: str) -> Optional[Customer]:
        return db.query(Customer).filter(Customer.id == customer_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[Customer]:
        return db.query(Customer).filter(Customer.email == email).first()

    @staticmethod
    def update_kyc_status(db: Session, customer_id: str, status: str) -> Optional[Customer]:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if customer:
            customer.kyc_status = status
            # Also update associated KYC record status
            kyc = db.query(KYCRecord).filter(KYCRecord.customer_id == customer_id).first()
            if kyc:
                kyc.status = status
                kyc.last_verified_at = datetime.datetime.utcnow()
            db.commit()
            db.refresh(customer)
        return customer

    @staticmethod
    def get_kyc_record(db: Session, customer_id: str) -> Optional[KYCRecord]:
        return db.query(KYCRecord).filter(KYCRecord.customer_id == customer_id).first()


class AccountRepository:
    @staticmethod
    def get_by_id(db: Session, account_id: str) -> Optional[Account]:
        return db.query(Account).filter(Account.id == account_id).first()

    @staticmethod
    def get_by_customer_id(db: Session, customer_id: str) -> List[Account]:
        return db.query(Account).filter(Account.customer_id == customer_id).all()

    @staticmethod
    def update_status(db: Session, account_id: str, status: str) -> Optional[Account]:
        account = db.query(Account).filter(Account.id == account_id).first()
        if account:
            account.status = status
            db.commit()
            db.refresh(account)
        return account


class CardRepository:
    @staticmethod
    def get_by_id(db: Session, card_id: str) -> Optional[Card]:
        return db.query(Card).filter(Card.id == card_id).first()

    @staticmethod
    def get_by_account_id(db: Session, account_id: str) -> List[Card]:
        return db.query(Card).filter(Card.account_id == account_id).all()

    @staticmethod
    def get_by_customer_id(db: Session, customer_id: str) -> List[Card]:
        return db.query(Card).join(Account).filter(Account.customer_id == customer_id).all()

    @staticmethod
    def block_card(db: Session, card_id: str, reason: str) -> Optional[Card]:
        card = db.query(Card).filter(Card.id == card_id).first()
        if card:
            card.status = "BLOCKED"
            card.block_reason = reason
            db.commit()
            db.refresh(card)
        return card

    @staticmethod
    def unblock_card(db: Session, card_id: str) -> Optional[Card]:
        card = db.query(Card).filter(Card.id == card_id).first()
        if card:
            card.status = "ACTIVE"
            card.block_reason = None
            db.commit()
            db.refresh(card)
        return card


class TransactionRepository:
    @staticmethod
    def get_by_id(db: Session, txn_id: str) -> Optional[Transaction]:
        return db.query(Transaction).filter(Transaction.id == txn_id).first()

    @staticmethod
    def get_by_account_id(db: Session, account_id: str, limit: int = 20) -> List[Transaction]:
        return db.query(Transaction).filter(Transaction.account_id == account_id).order_by(Transaction.timestamp.desc()).limit(limit).all()

    @staticmethod
    def get_by_customer_id(db: Session, customer_id: str, limit: int = 20) -> List[Transaction]:
        return db.query(Transaction).join(Account).filter(Account.customer_id == customer_id).order_by(Transaction.timestamp.desc()).limit(limit).all()

    @staticmethod
    def update_reversal_status(db: Session, txn_id: str, reversal_status: str) -> Optional[Transaction]:
        txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
        if txn:
            txn.reversal_status = reversal_status
            db.commit()
            db.refresh(txn)
        return txn


class CaseRepository:
    @staticmethod
    def get_by_id(db: Session, case_id: str) -> Optional[Case]:
        return db.query(Case).filter(Case.id == case_id).first()

    @staticmethod
    def get_by_customer_id(db: Session, customer_id: str) -> List[Case]:
        return db.query(Case).filter(Case.customer_id == customer_id).order_by(Case.created_at.desc()).all()

    @staticmethod
    def create_case(
        db: Session,
        customer_id: str,
        title: str,
        description: str,
        category: str,
        status: str = "OPEN",
        priority: str = "MEDIUM",
        assigned_role: str = "customer_support",
        sla_hours: int = 72
    ) -> Case:
        # Generate case ID (e.g., CASE-1001)
        import random
        case_num = random.randint(100000, 999999)
        case_id = f"CASE-{case_num}"
        
        sla_deadline = datetime.datetime.utcnow() + datetime.timedelta(hours=sla_hours)
        
        new_case = Case(
            id=case_id,
            customer_id=customer_id,
            title=title,
            description=description,
            category=category,
            status=status,
            priority=priority,
            assigned_role=assigned_role,
            sla_deadline=sla_deadline
        )
        db.add(new_case)
        db.commit()
        db.refresh(new_case)
        return new_case

    @staticmethod
    def update_case(db: Session, case_id: str, status: Optional[str] = None, priority: Optional[str] = None, assigned_role: Optional[str] = None) -> Optional[Case]:
        case = db.query(Case).filter(Case.id == case_id).first()
        if case:
            if status:
                case.status = status
            if priority:
                case.priority = priority
            if assigned_role:
                case.assigned_role = assigned_role
            db.commit()
            db.refresh(case)
        return case


class FraudRepository:
    @staticmethod
    def get_alert_by_id(db: Session, alert_id: str) -> Optional[FraudAlert]:
        return db.query(FraudAlert).filter(FraudAlert.id == alert_id).first()

    @staticmethod
    def get_alerts_by_customer(db: Session, customer_id: str) -> List[FraudAlert]:
        return db.query(FraudAlert).filter(FraudAlert.customer_id == customer_id).all()

    @staticmethod
    def create_alert(db: Session, txn_id: str, customer_id: str, severity: str, description: str) -> FraudAlert:
        import random
        alert_id = f"FRD-{random.randint(10000, 99999)}"
        new_alert = FraudAlert(
            id=alert_id,
            transaction_id=txn_id,
            customer_id=customer_id,
            severity=severity,
            description=description,
            status="OPEN"
        )
        db.add(new_alert)
        db.commit()
        db.refresh(new_alert)
        return new_alert

    @staticmethod
    def update_alert_status(db: Session, alert_id: str, status: str) -> Optional[FraudAlert]:
        alert = db.query(FraudAlert).filter(FraudAlert.id == alert_id).first()
        if alert:
            alert.status = status
            db.commit()
            db.refresh(alert)
        return alert


class AuditRepository:
    @staticmethod
    def log_action(db: Session, user_role: str, action: str, table_name: str, record_id: str, details: str) -> AuditLog:
        log = AuditLog(
            user_role=user_role,
            action=action,
            table_name=table_name,
            record_id=record_id,
            details=details
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log
