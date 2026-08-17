import os
import json
import datetime
from sqlalchemy.orm import Session
from src.database.connection import init_db, db_session
from src.database.models import (
    Customer, Account, Card, Transaction, Beneficiary,
    KYCRecord, Loan, Case, Complaint, FraudAlert
)

# Define seed directory
SEED_DIR = os.path.join("data", "seed")
os.makedirs(SEED_DIR, exist_ok=True)

# Synthetic Seed Data definition
CUSTOMERS = [
    {"id": "C101", "name": "Alice Smith", "email": "alice.smith@example.com", "phone": "+1-555-0101", "role": "retail", "kyc_status": "APPROVED"},
    {"id": "C102", "name": "Bob Jones", "email": "bob.jones@example.com", "phone": "+1-555-0102", "role": "retail", "kyc_status": "EXPIRED"},
    {"id": "C103", "name": "Charlie Brown", "email": "charlie.brown@example.com", "phone": "+1-555-0103", "role": "retail", "kyc_status": "PENDING"},
    {"id": "C104", "name": "Diana Prince", "email": "diana.prince@example.com", "phone": "+1-555-0104", "role": "premium", "kyc_status": "REJECTED"},
    {"id": "C105", "name": "Ethan Hunt", "email": "ethan.hunt@example.com", "phone": "+1-555-0105", "role": "vip", "kyc_status": "APPROVED"}
]

ACCOUNTS = [
    {"id": "A101", "customer_id": "C101", "account_type": "SAVINGS", "balance": 12500.50, "status": "ACTIVE"},
    {"id": "A102", "customer_id": "C102", "account_type": "SAVINGS", "balance": 450.00, "status": "ACTIVE"},
    {"id": "A103", "customer_id": "C103", "account_type": "SAVINGS", "balance": 7800.25, "status": "ACTIVE"},
    {"id": "A104", "customer_id": "C104", "account_type": "CURRENT", "balance": 54200.00, "status": "FROZEN"},
    {"id": "A105", "customer_id": "C105", "account_type": "SAVINGS", "balance": 999000.00, "status": "ACTIVE"}
]

CARDS = [
    {"id": "CARD101", "account_id": "A101", "card_type": "DEBIT", "card_holder_name": "Alice Smith", "status": "ACTIVE", "block_reason": None, "expiry_date": "12/28"},
    {"id": "CARD102", "account_id": "A102", "card_type": "DEBIT", "card_holder_name": "Bob Jones", "status": "ACTIVE", "block_reason": None, "expiry_date": "08/27"},
    {"id": "CARD103", "account_id": "A103", "card_type": "CREDIT", "card_holder_name": "Charlie Brown", "status": "BLOCKED", "block_reason": "Reported Lost", "expiry_date": "11/26"},
    {"id": "CARD105", "account_id": "A105", "card_type": "DEBIT", "card_holder_name": "Ethan Hunt", "status": "ACTIVE", "block_reason": None, "expiry_date": "04/29"}
]

TRANSACTIONS = [
    {"id": "TXN201", "account_id": "A101", "amount": 1500.00, "transaction_type": "DEBIT", "payment_method": "UPI", "status": "SUCCESS", "reversal_status": "NONE", "description": "Supermarket payment"},
    {"id": "TXN202", "account_id": "A102", "amount": 5000.00, "transaction_type": "DEBIT", "payment_method": "UPI", "status": "FAILED", "reversal_status": "PENDING", "description": "Failed Peer Transfer"},
    {"id": "TXN203", "account_id": "A103", "amount": 12000.00, "transaction_type": "CREDIT", "payment_method": "IMPS", "status": "SUCCESS", "reversal_status": "NONE", "description": "Salary Credit"},
    {"id": "TXN205", "account_id": "A105", "amount": 150000.00, "transaction_type": "DEBIT", "payment_method": "UPI", "status": "SUCCESS", "reversal_status": "NONE", "description": "High Value Transfer"}
]

KYC_RECORDS = [
    {"customer_id": "C101", "document_type": "PASSPORT", "document_number": "P7766554", "status": "VERIFIED", "last_verified_at": "2025-06-01", "expiry_date": "2030-06-01", "missing_documents": None},
    {"customer_id": "C102", "document_type": "PAN", "document_number": "PAN09090", "status": "EXPIRED", "last_verified_at": "2020-01-01", "expiry_date": "2025-01-01", "missing_documents": "Address Proof"},
    {"customer_id": "C103", "document_type": "AADHAAR", "document_number": "123456789012", "status": "PENDING", "last_verified_at": None, "expiry_date": None, "missing_documents": "Proof of Address"},
    {"customer_id": "C104", "document_type": "PAN", "document_number": "PAN11111", "status": "REJECTED", "last_verified_at": None, "expiry_date": None, "missing_documents": "Signature mismatch"},
    {"customer_id": "C105", "document_type": "PASSPORT", "document_number": "P0070070", "status": "VERIFIED", "last_verified_at": "2026-01-15", "expiry_date": "2036-01-15", "missing_documents": None}
]

CASES = [
    {"id": "CASE-88888", "customer_id": "C101", "title": "Address Update Request", "description": "Customer uploaded new utility bill for address update", "category": "GENERAL", "status": "OPEN", "priority": "LOW", "assigned_role": "customer_support", "days_ago": 1},
    {"id": "CASE-99999", "customer_id": "C103", "title": "Loan Inquiry Delay", "description": "Complaint regarding delayed loan feedback. Operations review required.", "category": "GENERAL", "status": "OPEN", "priority": "HIGH", "assigned_role": "customer_support", "days_ago": 3}
]

COMPLAINTS = [
    {"id": "CMP301", "customer_id": "C103", "case_id": "CASE-99999", "description": "Customer is extremely upset because they have received no loan status updates for 3 days.", "status": "PENDING", "priority": "HIGH", "days_ago": 3}
]

FRAUD_ALERTS = [
    {"id": "FRD-55555", "transaction_id": "TXN205", "customer_id": "C105", "severity": "HIGH", "status": "OPEN", "description": "Suspicious transaction detected from unrecognized device in alternate location"}
]


def write_json_seed_files():
    """Save synthetic data structures to data/seed/ json files."""
    data_map = {
        "customers.json": CUSTOMERS,
        "accounts.json": ACCOUNTS,
        "cards.json": CARDS,
        "transactions.json": TRANSACTIONS,
        "kyc_records.json": KYC_RECORDS,
        "cases.json": CASES,
        "fraud_alerts.json": FRAUD_ALERTS
    }
    
    for filename, data in data_map.items():
        filepath = os.path.join(SEED_DIR, filename)
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)
    print("Seed data successfully written to JSON files.")


def seed_database():
    """Populate SQLAlchemy database with seed data."""
    init_db()
    db: Session = db_session()
    
    try:
        # Check if database is already seeded
        if db.query(Customer).count() > 0:
            print("Database already contains data. Skipping seeding.")
            return

        print("Seeding database...")
        
        # 1. Customers
        customer_instances = {}
        for c in CUSTOMERS:
            cust = Customer(id=c["id"], name=c["name"], email=c["email"], phone=c["phone"], role=c["role"], kyc_status=c["kyc_status"])
            db.add(cust)
            customer_instances[c["id"]] = cust
        
        # 2. Accounts
        account_instances = {}
        for a in ACCOUNTS:
            acc = Account(id=a["id"], customer_id=a["customer_id"], account_type=a["account_type"], balance=a["balance"], status=a["status"])
            db.add(acc)
            account_instances[a["id"]] = acc

        # 3. Cards
        for c in CARDS:
            card = Card(id=c["id"], account_id=c["account_id"], card_type=c["card_type"], card_holder_name=c["card_holder_name"], status=c["status"], block_reason=c["block_reason"], expiry_date=c["expiry_date"])
            db.add(card)

        # 4. Transactions
        for t in TRANSACTIONS:
            txn = Transaction(id=t["id"], account_id=t["account_id"], amount=t["amount"], transaction_type=t["transaction_type"], payment_method=t["payment_method"], status=t["status"], reversal_status=t["reversal_status"], description=t["description"])
            db.add(txn)

        # 5. KYC Records
        for k in KYC_RECORDS:
            last_verified = datetime.datetime.strptime(k["last_verified_at"], "%Y-%m-%d") if k["last_verified_at"] else None
            expiry = datetime.datetime.strptime(k["expiry_date"], "%Y-%m-%d") if k["expiry_date"] else None
            kyc = KYCRecord(customer_id=k["customer_id"], document_type=k["document_type"], document_number=k["document_number"], status=k["status"], last_verified_at=last_verified, expiry_date=expiry, missing_documents=k["missing_documents"])
            db.add(kyc)

        # 6. Cases
        for c in CASES:
            created_time = datetime.datetime.utcnow() - datetime.timedelta(days=c["days_ago"])
            sla_time = created_time + datetime.timedelta(hours=72)
            case = Case(id=c["id"], customer_id=c["customer_id"], title=c["title"], description=c["description"], category=c["category"], status=c["status"], priority=c["priority"], assigned_role=c["assigned_role"], created_at=created_time, sla_deadline=sla_time)
            db.add(case)

        # 7. Complaints
        for cmp in COMPLAINTS:
            created_time = datetime.datetime.utcnow() - datetime.timedelta(days=cmp["days_ago"])
            complaint = Complaint(id=cmp["id"], customer_id=cmp["customer_id"], case_id=cmp["case_id"], description=cmp["description"], status=cmp["status"], priority=cmp["priority"], created_at=created_time)
            db.add(complaint)

        # 8. Fraud Alerts
        for f in FRAUD_ALERTS:
            alert = FraudAlert(id=f["id"], transaction_id=f["transaction_id"], customer_id=f["customer_id"], severity=f["severity"], status=f["status"], description=f["description"])
            db.add(alert)

        # Commit everything
        db.commit()
        print("Database seeded successfully.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    write_json_seed_files()
    seed_database()
