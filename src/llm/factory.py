import re
import logging
from typing import Optional
from src.llm.base import BaseLLMProvider
from src.llm.gemini import GeminiLLMProvider
from src.llm.groq import GroqLLMProvider
from config.settings import settings

logger = logging.getLogger(__name__)

class MockLLMProvider(BaseLLMProvider):
    """
    Mock LLM provider that simulates responses based on intent keywords.
    Grounded in context parameters to enable fully offline validation.
    """
    
    def generate_response(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 1000
    ) -> str:
        prompt_lower = prompt.lower()
        logger.info("Mock LLM generating deterministic response...")
        
        # 1. KYC Issue Workflow Mock
        if "kyc" in prompt_lower:
            if "expired" in prompt_lower or "expired" in prompt:
                return (
                    "Based on the KYC Policy, the customer's KYC has expired. "
                    "Their profile status is currently EXPIRED, which restricts high-value transactions (> $50,000). "
                    "To resolve this, the customer must submit Proof of Identity (POI) (such as Passport/PAN) and "
                    "Proof of Address (POA) (such as a utility bill less than 3 months old). "
                    "Once documents are submitted, we must update the KYC status to PENDING and create a Case "
                    "under the KYC category with MEDIUM priority assigned to the operations_manager for final approval. "
                    "\n\nSource Citation: [kyc/kyc_policy.md] Section: Re-KYC Operational SOP"
                )
            return (
                "For KYC inquiries, verify the current KYCRecord status. Standard retail updates occur every 5 years. "
                "Required documents include Proof of Identity and Proof of Address. "
                "Update status to PENDING on document upload and escalate to the operations manager. "
                "\n\nSource Citation: [kyc/kyc_policy.md] Section: Re-KYC Operational SOP"
            )
            
        # 2. Failed/Pending Transaction Mock
        elif "failed" in prompt_lower or "transaction" in prompt_lower or "payment" in prompt_lower:
            if "upi" in prompt_lower or "debit" in prompt_lower:
                return (
                    "Based on the Transaction Reversal SOP, when a UPI transaction fails but the account is debited, "
                    "the refund turnaround time (TAT) is 48 business hours. If the transaction occurred within 48 hours, "
                    "the customer should be advised that the auto-reversal is pending. "
                    "If it has exceeded 48 hours, this represents an SLA breach. "
                    "In this case, we must create a high-priority support Case (priority=HIGH) assigned to the payments_operator "
                    "role to resolve the failed payment manually. "
                    "\n\nSource Citation: [payments/transaction_reversal_sop.md] Section: Resolving Debited-Failed Transaction Complaints"
                )
            return (
                "Verify the status of the transaction in the system. FAILED transactions with PENDING reversal status "
                "trigger auto-refunds. UPI refund TAT is 48 hours, IMPS is 24 hours. If exceeded, open a Case with "
                "HIGH priority assigned to the payments_operator role."
                "\n\nSource Citation: [payments/transaction_reversal_sop.md] Section: Reversal and Refund Turnaround Times"
            )
            
        # 3. Card Block Mock
        elif "block" in prompt_lower or "lost" in prompt_lower or "card" in prompt_lower:
            return (
                "According to the Lost/Blocked Card SOP, requests to block lost or stolen cards must be handled immediately. "
                "Only authorized roles (customer_support, branch_operator, operations_manager) can perform blocks. "
                "We must lookup the card number, call the block_card tool with the reason (e.g. 'Reported Lost'), "
                "log this in the AuditLog database, and issue a card replacement. "
                "\n\nSource Citation: [cards/card_block_sop.md] Section: Card Blocking Process"
            )
            
        # 4. Complaint Escalation Mock
        elif "complaint" in prompt_lower or "pending" in prompt_lower or "sla" in prompt_lower:
            return (
                "Based on the Complaint Escalation SOP, support cases have a standard SLA of 72 hours (3 days). "
                "If a complaint is pending for 3 days or more, it breaches the SLA. "
                "We must escalate the Case by changing its status to ESCALATED, set the priority to HIGH, "
                "and reassign the case to the operations_manager role for priority review. "
                "\n\nSource Citation: [complaints/complaint_escalation_sop.md] Section: Escalation Rules for Pending Complaints"
            )
            
        # 5. Fraud Alert Mock
        elif "fraud" in prompt_lower or "suspicious" in prompt_lower or "alert" in prompt_lower:
            return (
                "Under the Fraud Playbook, a high-severity fraud alert is triggered by transactions > $100,000 "
                "or unrecognized device logins. The SOP dictates we must immediately freeze the account to prevent "
                "debits, create a CRITICAL priority Case categorized as FRAUD, assign it to the fraud_analyst role, "
                "and write an entry to the AuditLog database. "
                "\n\nSource Citation: [fraud/fraud_playbook.md] Section: Fraud Alert Action Protocol"
            )

        # 6. Fallback generic context parsing
        # Try to find text from retrieved context block
        context_match = re.search(r"context:\s*(.*?)\s*question:", prompt, re.DOTALL | re.IGNORECASE)
        if context_match and len(context_match.group(1)) > 50:
            snippet = context_match.group(1)[:300]
            return f"I have reviewed the policy guidelines: {snippet}... Based on this, please check the database and follow standard operations procedures."
            
        return "I am the BankOps AI Copilot. Please provide details regarding a customer, account, transaction, card block, or KYC query."


def get_llm_provider() -> BaseLLMProvider:
    """Factory to retrieve the selected LLM provider client."""
    provider_type = settings.LLM_PROVIDER.lower()
    
    if provider_type == "gemini" and settings.GEMINI_API_KEY:
        try:
            return GeminiLLMProvider()
        except Exception as e:
            logger.error(f"Failed to load Gemini LLM: {e}. Falling back to Mock.")
            
    elif provider_type == "groq" and settings.GROQ_API_KEY:
        try:
            return GroqLLMProvider()
        except Exception as e:
            logger.error(f"Failed to load Groq LLM: {e}. Falling back to Mock.")
            
    return MockLLMProvider()
