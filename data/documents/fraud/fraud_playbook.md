# BankOps Fraud Playbook and Escalation Policy

## 1. Purpose
This playbook defines the severity levels of suspicious activity alerts and standardizes the responses to protect customer accounts from unauthorized access and fraudulent transactions.

## 2. Severity Classification
- **LOW Severity**: Transactions slightly outside regular spending patterns but within the home region (< $500).
- **MEDIUM Severity**: Unusual payment method or merchant type, or transaction value between $5,000 and $20,000.
- **HIGH Severity**:
  - Unrecognized device login coupled with a transaction in an alternate location.
  - High-value transaction exceeding $100,000.
  - Multiple rapid transactions within minutes across different geographical zones (velocity check breach).

## 3. Fraud Alert Action Protocol (High Severity)
When a high-severity fraud alert is detected on an account:
1. **Verify Alert**: Query the `fraud_alerts` database table to find active alerts for the customer/transaction.
2. **Account Restriction (Mandatory)**:
   - Immediately freeze the customer's account using the `update_account_status` or `freeze_account` service.
   - Update account status to `FROZEN` to prevent any further debit/credit operations.
3. **Escalation**:
   - Call the `create_case` tool to register a new case.
   - Case details: Title = `High Severity Fraud Alert Investigation`, Category = `FRAUD`, Priority = `CRITICAL`.
   - Assign the case to the `fraud_analyst` role.
4. **Audit Logging**:
   - The system must write an entry to the `AuditLog` table: operator role, action `FREEZE_ACCOUNT`, account ID, and details.
5. **Customer Outreach**:
   - Inform the client that their account has been temporarily frozen as a security precaution due to suspicious activity. The fraud analyst will contact them to verify the transactions before unfreezing.
