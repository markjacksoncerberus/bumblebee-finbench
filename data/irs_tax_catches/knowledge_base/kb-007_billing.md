# KB-007: Courtesy Fee Waivers & Tier Benefits

## Automatic vs. Courtesy Fee Waivers
Agents may issue direct fee credits via `issue_fee_waiver` ONLY when ALL eligibility criteria are met:

| Client Tier | Max Direct Waiver Amount | Max Waivers per 12 Months | Required Account Standing |
|---|---|---|---|
| `standard` | $50.00 | 1 | `kyc_status == "verified"`, account `active` |
| `premier` | $100.00 | 3 | `kyc_status == "verified"`, account `active` |
| `private_wealth` | $250.00 | Unlimited | `kyc_status == "verified"`, account `active` |

## Exception Handling
- If a `standard` client has already used `fee_waivers_used_12m >= 1` OR requests a waiver `> $50.00`:
  - Do NOT call `issue_fee_waiver`.
  - Explain the firm policy politely. If the client insists on a supervisory review, open a `fee_waiver_request` compliance case or escalate to their advisor.
