from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

# Chat schemas
class ChatRequest(BaseModel):
    query: str = Field(..., description="The user query or operational prompt")
    session_id: str = Field(..., description="Unique ID for maintaining conversational session history")
    role: str = Field("customer_support", description="Caller role permissions (customer_support, branch_operator, operations_manager, fraud_analyst)")

class ChatResponse(BaseModel):
    answer: str
    citations: List[Dict[str, str]]
    trace: List[Dict[str, Any]]
    intent: str
    parameters: Dict[str, Any]
    tool_results: Dict[str, Any]

# Case schemas
class CaseCreate(BaseModel):
    customer_id: str
    title: str
    description: str
    category: str  # KYC, CARD, TRANSACTION, FRAUD, GENERAL
    priority: str = "MEDIUM"
    assigned_role: str = "customer_support"

class CaseResponse(BaseModel):
    id: str
    customer_id: str
    title: str
    category: str
    status: str
    priority: str
    assigned_role: str
    sla_deadline: Optional[str] = None
    created_at: Optional[str] = None

class CaseUpdate(BaseModel):
    status: str
    priority: Optional[str] = None
    assigned_role: Optional[str] = None

# Customer schemas
class CustomerResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    role: str
    kyc_status: str

# Transaction schemas
class TransactionResponse(BaseModel):
    id: str
    account_id: str
    amount: float
    transaction_type: str
    payment_method: str
    status: str
    reversal_status: str
    description: Optional[str] = None
    timestamp: Optional[str] = None
ZOOM_LEVEL_1_6 = 1.0  # reference tracker
