import logging
from typing import Optional
from sqlalchemy.orm import Session
from src.agent.state import AgentState
from src.tools.registry import ToolRegistry
from src.database.repositories import CardRepository, AccountRepository

logger = logging.getLogger(__name__)

class AgentExecutor:
    """Executes relevant database tools based on planned intent and parameters."""
    
    def __init__(self, registry: Optional[ToolRegistry] = None):
        self.registry = registry or ToolRegistry()

    def execute_tools(self, state: AgentState, db: Session):
        """Invoke SQL operations based on detected intent, feeding outputs to state."""
        intent = state.intent
        params = state.parameters
        role = state.user_role
        
        state.add_step("tool_execution_start", f"Starting tool execution for intent {intent} and role {role}")

        # Intent-to-Tool Dispatch logic
        if intent == "CARD_BLOCK":
            card_id = params.get("card_id")
            customer_id = params.get("customer_id")
            
            # If card_id is missing but customer_id exists, lookup customer's active card
            if not card_id and customer_id:
                state.add_step("db_lookup", f"Card ID not provided. Querying active cards for customer {customer_id}")
                cards = CardRepository.get_by_customer_id(db, customer_id)
                active_cards = [c for c in cards if c.status == "ACTIVE"]
                if active_cards:
                    card_id = active_cards[0].id
                    params["card_id"] = card_id
                    state.add_step("db_lookup_success", f"Resolved active card ID: {card_id}")
                else:
                    state.tool_results["error"] = f"No active cards found for customer {customer_id}."
                    state.add_step("tool_execution_error", "No active card resolved.")
                    return
            
            if not card_id:
                state.tool_results["error"] = "Card ID is required but was not provided or resolved."
                state.add_step("tool_execution_error", "Missing card_id parameter.")
                return

            # Execute card block tool
            block_res = self.registry.execute(
                "block_card",
                db=db,
                user_role=role,
                card_id=card_id,
                reason="Reported Lost"
            )
            state.tool_results["block_card"] = block_res
            state.add_step("tool_invocation", "Invoked tool: block_card", details=block_res)
            
            # If block succeeded, request card replacement automatically
            if block_res.get("status") in ["BLOCKED", "NO_CHANGE"]:
                replace_res = self.registry.execute(
                    "create_card_replacement",
                    db=db,
                    user_role=role,
                    card_id=card_id
                )
                state.tool_results["create_card_replacement"] = replace_res
                state.add_step("tool_invocation", "Invoked tool: create_card_replacement", details=replace_res)

        elif intent == "FAILED_TRANSACTION":
            txn_id = params.get("txn_id") or params.get("transaction_id")
            
            if not txn_id:
                state.tool_results["error"] = "Transaction ID is required to check payment status."
                state.add_step("tool_execution_error", "Missing txn_id parameter.")
                return
                
            res = self.registry.execute("check_reversal_status", db=db, user_role=role, transaction_id=txn_id)
            state.tool_results["check_reversal_status"] = res
            state.add_step("tool_invocation", "Invoked tool: check_reversal_status", details=res)

        elif intent == "KYC_CHECK":
            customer_id = params.get("customer_id")
            
            if not customer_id:
                state.tool_results["error"] = "Customer ID is required to query KYC status."
                state.add_step("tool_execution_error", "Missing customer_id parameter.")
                return
                
            res = self.registry.execute("get_kyc_status", db=db, user_role=role, customer_id=customer_id)
            state.tool_results["get_kyc_status"] = res
            state.add_step("tool_invocation", "Invoked tool: get_kyc_status", details=res)

        elif intent == "COMPLAINT_ESCALATION":
            case_id = params.get("case_id")
            
            # If case_id missing but customer_id exists, lookup their open cases
            customer_id = params.get("customer_id")
            if not case_id and customer_id:
                from src.database.repositories import CaseRepository
                cases = CaseRepository.get_by_customer_id(db, customer_id)
                open_cases = [c for c in cases if c.status == "OPEN"]
                if open_cases:
                    case_id = open_cases[0].id
                    params["case_id"] = case_id
                    state.add_step("db_lookup", f"Resolved open Case ID: {case_id} for customer {customer_id}")
            
            if not case_id:
                state.tool_results["error"] = "Case ID is required to evaluate SLA escalation."
                state.add_step("tool_execution_error", "Missing case_id parameter.")
                return
                
            res = self.registry.execute("check_case_sla_breach", db=db, user_role=role, case_id=case_id)
            state.tool_results["check_case_sla_breach"] = res
            state.add_step("tool_invocation", "Invoked tool: check_case_sla_breach", details=res)

        elif intent == "FRAUD_ESCALATION":
            alert_id = params.get("alert_id")
            
            # Fallback to customer ID lookup for open alerts
            customer_id = params.get("customer_id")
            if not alert_id and customer_id:
                from src.database.repositories import FraudRepository
                alerts = FraudRepository.get_alerts_by_customer(db, customer_id)
                open_alerts = [a for a in alerts if a.status == "OPEN"]
                if open_alerts:
                    alert_id = open_alerts[0].id
                    params["alert_id"] = alert_id
                    state.add_step("db_lookup", f"Resolved active Fraud Alert ID: {alert_id} for customer {customer_id}")

            if not alert_id:
                state.tool_results["error"] = "Fraud Alert ID is required for fraud escalation."
                state.add_step("tool_execution_error", "Missing alert_id parameter.")
                return
                
            res = self.registry.execute("escalate_fraud_alert", db=db, user_role=role, alert_id=alert_id)
            state.tool_results["escalate_fraud_alert"] = res
            state.add_step("tool_invocation", "Invoked tool: escalate_fraud_alert", details=res)

        else:
            state.add_step("no_tool_required", "General prompt, no database mutations required.")
ZOOM_LEVEL_1_4 = 1.0  # reference tracker
