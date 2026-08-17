# 🏦 BankOps AI — System Quality Evaluation Report
**Date:** 2026-08-17
**Total Test Cases Evaluated:** 5

## 📊 Summary Performance Metrics
| Metric | Average Score | Description |
|---|---|---|
| **Retrieval Recall@1** | 80.0% | Expected policy returned as Rank 1 |
| **Retrieval Recall@3** | 80.0% | Expected policy returned in Top 3 |
| **Retrieval MRR** | 0.8 | Reciprocal rank effectiveness |
| **RAG Citation Accuracy** | 80.0% | Ground truth document explicitly cited |
| **RAG Groundedness** | 100.0% | Answer matches terms in retrieved policies |
| **Agent Intent Accuracy** | 80.0% | Correct intent routing category |
| **Agent Parameter Accuracy** | 60.0% | Parameters resolved from text or memory |
| **Agent Step Efficiency** | 100.0% | Step loop count inside limit (< 10) |
| **Average Latency** | 1.3515s | Total Turnaround Processing Time |

## 🔍 Detailed Test Case Runs
### Case TC01: Customer KYC has expired. What should we do to update it?...
- **Query:** *Customer KYC has expired. What should we do to update it?*
- **Intent Accuracy:** 100.0% (Expected: `KYC_CHECK`, Actual: `KYC_CHECK`)
- **Retrieval Recall@1:** 100.0% (Expected Doc: `kyc/kyc_policy.md`)
- **Citations Correct:** 100.0%
- **Groundedness Score:** 100.0%
- **Step count:** 9 steps
- **Tools Invoked:** `['error']`
- **Agent Response snippet:**
  > Based on the KYC Policy, the customer's KYC has expired. Their profile status is currently EXPIRED, which restricts high-value transactions (> $50,000). To reso...

### Case TC02: Customer Bob says a UPI payment failed but the account was d...
- **Query:** *Customer Bob says a UPI payment failed but the account was debited. Reversal is pending.*
- **Intent Accuracy:** 100.0% (Expected: `FAILED_TRANSACTION`, Actual: `FAILED_TRANSACTION`)
- **Retrieval Recall@1:** 100.0% (Expected Doc: `payments/transaction_reversal_sop.md`)
- **Citations Correct:** 100.0%
- **Groundedness Score:** 100.0%
- **Step count:** 9 steps
- **Tools Invoked:** `['error']`
- **Agent Response snippet:**
  > Based on the Transaction Reversal SOP, when a UPI transaction fails but the account is debited, the refund turnaround time (TAT) is 48 business hours. If the tr...

### Case TC03: Customer lost their card and wants it blocked. Please assist...
- **Query:** *Customer lost their card and wants it blocked. Please assist immediately.*
- **Intent Accuracy:** 100.0% (Expected: `CARD_BLOCK`, Actual: `CARD_BLOCK`)
- **Retrieval Recall@1:** 100.0% (Expected Doc: `cards/card_block_sop.md`)
- **Citations Correct:** 100.0%
- **Groundedness Score:** 100.0%
- **Step count:** 9 steps
- **Tools Invoked:** `['error']`
- **Agent Response snippet:**
  > According to the Lost/Blocked Card SOP, requests to block lost or stolen cards must be handled immediately. Only authorized roles (customer_support, branch_oper...

### Case TC04: Customer's complaint has been pending for three days. Verify...
- **Query:** *Customer's complaint has been pending for three days. Verify case details.*
- **Intent Accuracy:** 100.0% (Expected: `COMPLAINT_ESCALATION`, Actual: `COMPLAINT_ESCALATION`)
- **Retrieval Recall@1:** 100.0% (Expected Doc: `complaints/complaint_escalation_sop.md`)
- **Citations Correct:** 100.0%
- **Groundedness Score:** 100.0%
- **Step count:** 9 steps
- **Tools Invoked:** `['error']`
- **Agent Response snippet:**
  > Based on the Complaint Escalation SOP, support cases have a standard SLA of 72 hours (3 days). If a complaint is pending for 3 days or more, it breaches the SLA...

### Case TC05: Suspicious transaction was detected. What should the operati...
- **Query:** *Suspicious transaction was detected. What should the operations team do in this fraud case?*
- **Intent Accuracy:** 0.0% (Expected: `FRAUD_ESCALATION`, Actual: `FAILED_TRANSACTION`)
- **Retrieval Recall@1:** 0.0% (Expected Doc: `fraud/fraud_playbook.md`)
- **Citations Correct:** 0.0%
- **Groundedness Score:** 100.0%
- **Step count:** 9 steps
- **Tools Invoked:** `['error']`
- **Agent Response snippet:**
  > Based on the Transaction Reversal SOP, when a UPI transaction fails but the account is debited, the refund turnaround time (TAT) is 48 business hours. If the tr...
