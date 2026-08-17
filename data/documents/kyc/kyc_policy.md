# BankOps KYC Policy and SOP

## 1. KYC Overview and Frequency
All customer accounts must undergo periodic KYC (Know Your Customer) updates to ensure compliance with anti-money laundering (AML) guidelines:
- **Retail Customers**: Every 5 years.
- **VIP & Premium Customers**: Every 10 years.
- **High-Risk Accounts**: Every 2 years.

## 2. Handling KYC Expiry (EXPIRED Status)
When a client's KYC credentials exceed their validity, the customer profile is marked as `EXPIRED`.
- **Transaction Limits**: High-value transactions exceeding $50,000 are auto-blocked.
- **Account Grace Period**: The customer is granted a 30-day grace period from the date of expiry to upload renewed papers.
- **Account Freeze**: If no documents are verified after 30 days, the account is restricted to `FROZEN` status.

## 3. Mandatory KYC Documentation
To resolve an expired or rejected KYC status, customers must submit:
- **Proof of Identity (POI)**: Passport, Aadhaar Card, PAN Card, or Driver's License.
- **Proof of Address (POA)**: Utility bill (electricity/water/gas) less than 3 months old, bank account statement, or registered lease agreement.

## 4. Re-KYC Operational SOP
When a customer queries their expired KYC status:
1. **Identify Missing Documents**: Query the KYCRecord database table to check which documents are flagged as missing or expired.
2. **Notification**: Instruct the customer to submit the missing documents (e.g., Proof of Address) via the digital banking portal or at a branch.
3. **Escalation & Review**:
   - Immediately update the customer's KYC status to `PENDING` once documents are submitted.
   - Create a `Case` in the database under category `KYC` with priority `MEDIUM` and assign it to the `operations_manager` for manual document review and final verification.
4. **Final Approval**: Upon successful verification by the manager, update the KYC status to `APPROVED`.
