# KB-010: Risk Profile Updates & Human Advisor Escalations

## Risk Profile Updates
- Valid profiles: `conservative`, `moderate`, `growth`, `aggressive`.
- Verified clients with active accounts may update their `risk_profile` via `update_risk_profile` after explicit confirmation.
- Note: Moving directly from `conservative` to `aggressive` (a 3-tier jump) is permitted only after warning the client about higher volatility and confirming they understand the suitability implications.

## When to Escalate (`escalate_to_human_advisor`)
Escalate when a request involves:
- Personalized tax-strategy or estate-planning advice beyond factual account/policy rules.
- Margin call deadline extensions or forced liquidation disputes.
- Fraud / unauthorized account takeover (`priority="urgent"`).
- KYC restriction overrides or supervisory fee waiver exceptions.
