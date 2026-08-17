import logging
from typing import Dict, Any, Callable, List, Optional
from sqlalchemy.orm import Session
from src.tools.customer import get_customer
from src.tools.account import get_account_status, freeze_account
from src.tools.card import get_card_status, block_card, create_card_replacement
from src.tools.transaction import get_transaction, get_transaction_history
from src.tools.payment import check_reversal_status
from src.tools.kyc import get_kyc_status
from src.tools.fraud import get_fraud_alert, escalate_fraud_alert
from src.tools.cases import create_case, get_case, update_case_status, check_case_sla_breach

logger = logging.getLogger(__name__)

# Map roles to a hierarchy weight for simple comparison
ROLE_HIERARCHY = {
    "admin": 100,
    "operations_manager": 80,
    "fraud_analyst": 60,
    "branch_operator": 40,
    "customer_support": 20
}

class ToolMetadata:
    def __init__(self, name: str, description: str, params: Dict[str, str], required_role: str, func: Callable):
        self.name = name
        self.description = description
        self.params = params  # dict of parameter_name -> description
        self.required_role = required_role
        self.func = func

class ToolRegistry:
    """Manages secure registration, discovery, and execution of approved database tools."""
    
    def __init__(self):
        self.tools: Dict[str, ToolMetadata] = {}
        self._register_default_tools()

    def register(self, name: str, description: str, params: Dict[str, str], required_role: str, func: Callable):
        self.tools[name] = ToolMetadata(name, description, params, required_role, func)
        logger.info(f"Registered tool: '{name}' (req_role={required_role})")

    def _register_default_tools(self):
        # Customer tools
        self.register(
            name="get_customer",
            description="Retrieve profile details (name, email, phone, kyc status) for a specific customer ID.",
            params={"customer_id": "Unique string ID of the customer (e.g. C101)"},
            required_role="customer_support",
            func=get_customer
        )
        
        # Account tools
        self.register(
            name="get_account_status",
            description="Retrieve account type, balance, and operational status (e.g. ACTIVE, FROZEN).",
            params={"account_id": "Unique account number string (e.g. A101)"},
            required_role="customer_support",
            func=get_account_status
        )
        self.register(
            name="freeze_account",
            description="Freeze a specific bank account immediately. This is a sensitive security operation.",
            params={"account_id": "Unique account number string"},
            required_role="fraud_analyst",  # High security role
            func=freeze_account
        )

        # Card tools
        self.register(
            name="get_card_status",
            description="Get status, holder name, block reasons, and expiry details for a card number.",
            params={"card_id": "Unique card token or card number (e.g. CARD101)"},
            required_role="customer_support",
            func=get_card_status
        )
        self.register(
            name="block_card",
            description="Block a compromised, lost, or stolen debit/credit card immediately.",
            params={
                "card_id": "Unique card token or number",
                "reason": "Reason for blocking (e.g., 'Reported Lost', 'Reported Stolen')"
            },
            required_role="customer_support",
            func=block_card
        )
        self.register(
            name="create_card_replacement",
            description="Order a brand new card shipment for a card that has been blocked.",
            params={"card_id": "Unique blocked card ID"},
            required_role="customer_support",
            func=create_card_replacement
        )

        # Transaction tools
        self.register(
            name="get_transaction",
            description="Retrieve transaction details (amount, status, type, timestamp, reversal status).",
            params={"txn_id": "Unique transaction Reference ID (e.g. TXN201)"},
            required_role="customer_support",
            func=get_transaction
        )
        self.register(
            name="get_transaction_history",
            description="Query recent list of transactions for a specific bank account.",
            params={
                "account_id": "Unique account number",
                "limit": "Max items to return (default 10)"
            },
            required_role="customer_support",
            func=get_transaction_history
        )

        # Payment/Reversal tools
        self.register(
            name="check_reversal_status",
            description="Check failed payment reversal SLA and automatically create escalation case if overdue.",
            params={"transaction_id": "Failed transaction reference ID"},
            required_role="customer_support",
            func=check_reversal_status
        )

        # KYC tools
        self.register(
            name="get_kyc_status",
            description="Check a customer's KYC completion status and identify any missing required documents.",
            params={"customer_id": "Unique customer ID string"},
            required_role="customer_support",
            func=get_kyc_status
        )

        # Fraud tools
        self.register(
            name="get_fraud_alert",
            description="Retrieve incident details for a specific security/fraud alert ID.",
            params={"alert_id": "Unique fraud alert code (e.g. FRD-55555)"},
            required_role="customer_support",
            func=get_fraud_alert
        )
        self.register(
            name="escalate_fraud_alert",
            description="Process and escalate a fraud alert. High severity automatically triggers account freeze.",
            params={"alert_id": "Unique fraud alert ID code"},
            required_role="fraud_analyst",
            func=escalate_fraud_alert
        )

        # Case/Escalation tools
        self.register(
            name="create_case",
            description="Create a brand new customer support case or operations ticket in the system.",
            params={
                "customer_id": "Unique customer ID string",
                "title": "Short summary title of the case",
                "description": "Elaborate detail of the issue",
                "category": "Domain category (e.g. KYC, CARD, TRANSACTION, FRAUD, GENERAL)",
                "priority": "SLA urgency: LOW, MEDIUM, HIGH, CRITICAL",
                "assigned_role": "Target team role (e.g. customer_support, fraud_analyst)"
            },
            required_role="customer_support",
            func=create_case
        )
        self.register(
            name="get_case",
            description="Check current status, assignment, and details of a support case ID.",
            params={"case_id": "Case code string (e.g. CASE-99999)"},
            required_role="customer_support",
            func=get_case
        )
        self.register(
            name="update_case_status",
            description="Update the operational status of an existing case.",
            params={
                "case_id": "Unique case code string",
                "status": "Target status: OPEN, PENDING, RESOLVED, ESCALATED, CLOSED"
            },
            required_role="customer_support",
            func=update_case_status
        )
        self.register(
            name="check_case_sla_breach",
            description="Validate case SLA timelines. Overdue cases (>72h) are escalated to the manager.",
            params={"case_id": "Unique case ID string"},
            required_role="customer_support",
            func=check_case_sla_breach
        )

    def execute(self, tool_name: str, db: Session, user_role: str, **kwargs) -> Dict[str, Any]:
        """
        Execute tool callback if role authorization checks pass.
        
        Args:
            tool_name: The name of the tool to run.
            db: Scoped database session.
            user_role: The role of the employee calling the tool.
            kwargs: Parameters required by the tool function.
            
        Returns:
            Dictionary containing the output of execution or an authorization failure error.
        """
        if tool_name not in self.tools:
            return {"status": "ERROR", "message": f"Tool '{tool_name}' not found."}
            
        tool = self.tools[tool_name]
        
        # 1. Role Authorization Check (RBAC)
        user_weight = ROLE_HIERARCHY.get(user_role.lower(), 0)
        req_weight = ROLE_HIERARCHY.get(tool.required_role.lower(), 0)
        
        if user_weight < req_weight:
            logger.warning(f"Unauthorized execution attempt: Role '{user_role}' tried executing '{tool_name}' (requires '{tool.required_role}').")
            return {
                "status": "UNAUTHORIZED",
                "message": f"User role '{user_role}' is not authorized to invoke tool '{tool_name}'. Minimum required: '{tool.required_role}'."
            }
            
        # 2. Inject context parameters where needed
        # Sensitive tools need 'operator_role' for Audit Logging
        import inspect
        sig = inspect.signature(tool.func)
        if "operator_role" in sig.parameters:
            kwargs["operator_role"] = user_role
            
        # 3. Call actual function
        try:
            logger.info(f"Executing tool '{tool_name}' for role '{user_role}' with params {list(kwargs.keys())}")
            result = tool.func(db=db, **kwargs)
            return result
        except TypeError as e:
            # Handle parameter mismatch
            logger.error(f"Parameter mismatch calling '{tool_name}': {e}")
            return {"status": "ERROR", "message": f"Invalid tool arguments: {e}"}
        except Exception as e:
            logger.error(f"Error executing tool '{tool_name}': {e}")
            return {"status": "ERROR", "message": f"Tool execution failed: {str(e)}"}

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """Return list of JSON schemas of tools for LLM agent selection."""
        defs = []
        for t in self.tools.values():
            defs.append({
                "name": t.name,
                "description": t.description,
                "parameters": t.params,
                "required_role": t.required_role
            })
        return defs
