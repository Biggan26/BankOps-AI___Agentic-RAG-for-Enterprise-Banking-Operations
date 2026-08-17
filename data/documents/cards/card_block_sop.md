# BankOps SOP for Lost/Blocked Card Procedures

## 1. Objective
This SOP establishes the guidelines for handling requests from customers to block lost, stolen, or compromised debit or credit cards. Blocking must be performed immediately to prevent unauthorized access and financial loss.

## 2. Card Validation and Roles
- **Authorized Personnel**: Only employees in the roles of `customer_support`, `branch_operator`, or `operations_manager` are authorized to block cards. If the user's role is not authorized, block requests must be denied and escalated.
- **Verification**: The operator must verify that:
  1. The card exists in the system.
  2. The card is currently in an `ACTIVE` status.
  3. The card belongs to the customer initiating the request.

## 3. Card Blocking Process
1. **Lookup Card Info**: Query the card database table to check its status.
2. **Execute Block Tool**: Call the approved `block_card` tool. Provide the card number and the reason (e.g., `Reported Lost` or `Reported Stolen`).
3. **Audit Log Requirements**:
   - The blocking tool must write an entry to the `AuditLog` table.
   - Record the operator's role, the action `BLOCK_CARD`, the card ID, and the blocking reason.
4. **Card Replacement**:
   - Offer the customer a replacement card.
   - If requested, call the `create_card_replacement` tool to queue a new card shipment.

## 4. Unblocking Rules
- A card blocked due to being "Lost" or "Stolen" **cannot** be unblocked. A new replacement card must be issued.
- Cards blocked due to temporary freeze (e.g. incorrect PIN entered 3 times) can be unblocked using the `unblock_card` tool after identity verification.
