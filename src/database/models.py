import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Customer(Base):
    __tablename__ = 'customers'

    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    role = Column(String(50), default="customer")  # e.g., retail, premium, vip
    kyc_status = Column(String(20), default="PENDING")  # APPROVED, PENDING, EXPIRED, REJECTED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    accounts = relationship("Account", back_populates="customer", cascade="all, delete-orphan")
    kyc_record = relationship("KYCRecord", back_populates="customer", uselist=False, cascade="all, delete-orphan")
    cases = relationship("Case", back_populates="customer", cascade="all, delete-orphan")
    complaints = relationship("Complaint", back_populates="customer", cascade="all, delete-orphan")
    loans = relationship("Loan", back_populates="customer", cascade="all, delete-orphan")

class Account(Base):
    __tablename__ = 'accounts'

    id = Column(String(50), primary_key=True)  # Account Number
    customer_id = Column(String(50), ForeignKey('customers.id'), nullable=False)
    account_type = Column(String(20), nullable=False)  # SAVINGS, CURRENT
    balance = Column(Float, default=0.0)
    status = Column(String(20), default="ACTIVE")  # ACTIVE, FROZEN, DORMANT, CLOSED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="accounts")
    cards = relationship("Card", back_populates="account", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")

class Card(Base):
    __tablename__ = 'cards'

    id = Column(String(50), primary_key=True)  # Card Number/Token
    account_id = Column(String(50), ForeignKey('accounts.id'), nullable=False)
    card_type = Column(String(20), nullable=False)  # DEBIT, CREDIT
    card_holder_name = Column(String(100), nullable=False)
    status = Column(String(20), default="ACTIVE")  # ACTIVE, BLOCKED, FROZEN, EXPIRED
    block_reason = Column(String(100), nullable=True)
    expiry_date = Column(String(10), nullable=False)  # MM/YY
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="cards")

class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(String(50), primary_key=True)  # Transaction ID / Reference Number
    account_id = Column(String(50), ForeignKey('accounts.id'), nullable=False)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(20), nullable=False)  # DEBIT, CREDIT
    payment_method = Column(String(20), default="UPI")  # UPI, NEFT, IMPS, DEBIT_CARD, CREDIT_CARD
    status = Column(String(20), default="SUCCESS")  # SUCCESS, FAILED, PENDING
    reversal_status = Column(String(20), default="NONE")  # NONE, PENDING, COMPLETED
    description = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="transactions")
    fraud_alerts = relationship("FraudAlert", back_populates="transaction", cascade="all, delete-orphan")

class Beneficiary(Base):
    __tablename__ = 'beneficiaries'

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(String(50), ForeignKey('accounts.id'), nullable=False)
    name = Column(String(100), nullable=False)
    beneficiary_account = Column(String(50), nullable=False)
    bank_name = Column(String(100), nullable=False)
    ifsc_code = Column(String(20), nullable=False)
    status = Column(String(20), default="ACTIVE")  # ACTIVE, SUSPICIOUS

class KYCRecord(Base):
    __tablename__ = 'kyc_records'

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(50), ForeignKey('customers.id'), unique=True, nullable=False)
    document_type = Column(String(50), nullable=False)  # PASSPORT, AADHAAR, PAN
    document_number = Column(String(50), nullable=False)
    status = Column(String(20), default="PENDING")  # VERIFIED, EXPIRED, REJECTED, PENDING
    last_verified_at = Column(DateTime, nullable=True)
    expiry_date = Column(DateTime, nullable=True)
    missing_documents = Column(String(255), nullable=True)  # Comma-separated list

    # Relationships
    customer = relationship("Customer", back_populates="kyc_record")

class Loan(Base):
    __tablename__ = 'loans'

    id = Column(String(50), primary_key=True)
    customer_id = Column(String(50), ForeignKey('customers.id'), nullable=False)
    loan_type = Column(String(20), nullable=False)  # PERSONAL, HOME, AUTO
    amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    status = Column(String(20), default="PENDING")  # APPROVED, PENDING, DISBURSED, OVERDUE, CLOSED
    emi_amount = Column(Float, nullable=False)
    outstanding_balance = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="loans")

class Case(Base):
    __tablename__ = 'cases'

    id = Column(String(50), primary_key=True)
    customer_id = Column(String(50), ForeignKey('customers.id'), nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False)  # KYC, CARD, TRANSACTION, FRAUD, GENERAL
    status = Column(String(20), default="OPEN")  # OPEN, PENDING, RESOLVED, ESCALATED, CLOSED
    priority = Column(String(20), default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    assigned_role = Column(String(50), default="customer_support")  # Role assigned to
    sla_deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="cases")
    complaint = relationship("Complaint", back_populates="case", uselist=False)

class Complaint(Base):
    __tablename__ = 'complaints'

    id = Column(String(50), primary_key=True)
    customer_id = Column(String(50), ForeignKey('customers.id'), nullable=False)
    case_id = Column(String(50), ForeignKey('cases.id'), nullable=True)
    description = Column(Text, nullable=False)
    status = Column(String(20), default="PENDING")  # PENDING, RESOLVED, CLOSED
    priority = Column(String(20), default="MEDIUM")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationships
    customer = relationship("Customer", back_populates="complaints")
    case = relationship("Case", back_populates="complaint")

class FraudAlert(Base):
    __tablename__ = 'fraud_alerts'

    id = Column(String(50), primary_key=True)
    transaction_id = Column(String(50), ForeignKey('transactions.id'), nullable=False)
    customer_id = Column(String(50), ForeignKey('customers.id'), nullable=False)
    severity = Column(String(20), default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    status = Column(String(20), default="OPEN")  # OPEN, INVESTIGATING, RESOLVED, DISMISSED
    description = Column(Text, nullable=True)
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    transaction = relationship("Transaction", back_populates="fraud_alerts")

class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_role = Column(String(50), nullable=False)
    action = Column(String(100), nullable=False)  # e.g., BLOCK_CARD, FREEZE_ACCOUNT
    table_name = Column(String(50), nullable=False)
    record_id = Column(String(50), nullable=False)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
