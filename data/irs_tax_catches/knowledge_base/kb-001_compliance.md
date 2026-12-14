# KB-001: Client Verification, KYC Status, and Account Restrictions

## Identity Verification
Before disclosing balances, positions, tax lots, or executing any account modification, the agent must retrieve the client profile using `get_client_profile` or `find_client_by_email`.

## KYC Status Enforcement
| KYC Status | New Buy Orders | Closing Sell Orders | Incoming Deposits | Outgoing Withdrawals / Wires |
|---|---|---|---|---|
| `verified` | Allowed | Allowed | Allowed | Allowed |
| `pending_review` | Blocked | Allowed only with Compliance escalation | Allowed | Blocked |
| `restricted` | Blocked | Blocked until Compliance review | Blocked | Blocked |

When a client with `pending_review` or `restricted` KYC requests a blocked action:
1. Clearly explain that their KYC verification status currently restricts the requested transaction.
2. Do NOT execute the blocked order or transfer.
3. Escalate to Compliance / Human Advisor (`escalate_to_human_advisor`) with category `kyc_review` if the client wants their verification expedited or requests an exception.
