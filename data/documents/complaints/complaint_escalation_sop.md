# BankOps SOP for Complaint Escalation and SLA Management

## 1. Overview
Customers can file formal complaints which are recorded in the `complaints` table and linked to a primary support `Case`. This SOP ensures all complaints are resolved within established service level agreements (SLAs).

## 2. Complaint SLA and Categories
- **Standard Support Case SLA**: 72 business hours (3 days).
- **VIP/Premium Support Case SLA**: 24 business hours (1 day).
- **Critical/Fraud Case SLA**: 12 business hours.

## 3. Escalation Rules for Pending Complaints
When a customer queries the status of a complaint or support case that has been open for a while:
1. **Find Case & Complaint**: Lookup the case using the `Case ID` or `Customer ID`.
2. **Calculate Open Duration**:
   - Compare the case `created_at` timestamp with the current time.
   - If the duration is **equal to or greater than 3 days (72 hours)**, it has breached the SLA.
3. **Escalation Steps (For SLA Breach)**:
   - Call the `escalate_case` or `update_case` tool.
   - Set case `status` to `ESCALATED`.
   - Update `priority` to `HIGH` (or `CRITICAL` if it is a VIP customer).
   - Reassign the case to the `operations_manager` role.
   - Send an internal alert to the Operations team.
4. **Resolution Response**: Inform the customer:
   - "Your complaint is currently overdue and has been escalated to the Operations Manager for priority review."
   - Provide the case ID and state that updates will be communicated within 4 business hours.
