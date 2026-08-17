# BankOps SOP for Failed Transactions and Reversals

## 1. Scope
This standard operating procedure (SOP) outlines the actions required when a customer reports that a transaction (specifically UPI, IMPS, or NEFT) failed but their bank account was debited.

## 2. Reversal and Refund Turnaround Times (TAT)
The default automated resolution times for debited-but-failed payments are:
- **UPI (Unified Payments Interface)**: 48 business hours (T+2 days).
- **IMPS (Immediate Payment Service)**: 24 business hours (T+1 day).
- **NEFT/RTGS**: 2 business hours.

## 3. Resolving Debited-Failed Transaction Complaints
When a customer complains about a failed transaction where funds were deducted:
1. **Query Transaction Details**: Retrieve the transaction record from the database using the Transaction ID or Account ID.
2. **Verify Statuses**:
   - Confirm that the transaction status is `FAILED`.
   - Check the `reversal_status` column. If it is `PENDING`, the system has registered the auto-reversal.
3. **Apply SLA Timing Rules**:
   - **Under SLA Timeline (<= 48 hours)**: Inform the customer that the automated reversal process is active. The funds will return to their account within the 48-hour SLA (for UPI) or 24-hour SLA (for IMPS). No manual escalation is needed.
   - **Over SLA Timeline (> 48 hours)**: If the transaction occurred more than 48 hours ago and the status is still `FAILED` / `reversal_status` is `PENDING`, this represents an SLA breach.
4. **Escalation Protocol**:
   - Create a support `Case` with title `Failed UPI Transaction Reversal SLA Breach`.
   - Set the category to `TRANSACTION` and priority to `HIGH`.
   - Assign the case to the `operations_manager` or `payments_operator` role.
   - Log the action in the Audit Log.
5. **Resolution Notification**: Tell the customer that a high-priority operational case has been opened and will be investigated manually within 12 business hours.
