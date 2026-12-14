# KB-004: Margin Requirements, Margin Calls, and Pattern Day Trader (PDT) Rules

## Margin Equity & Maintenance Requirement
- **Account Equity** = `cash_balance` + `total_market_value` - `margin_debt`.
- **Maintenance Margin Requirement** = sum over marginable positions of (`position_market_value * maintenance_req_pct`) + 100% of non-marginable positions.
- An account is in a **Margin Call** whenever `margin_debt > 0` and `account_equity < maintenance_margin_requirement`.

## Margin Call Restrictions
While an account is in a margin call:
- ALL withdrawals (ACH, wire, internal journals out) are **BLOCKED**.
- ALL new buy orders are **BLOCKED**.
- Clients may resolve a margin call by: (a) depositing cash (`ach_deposit` or `internal_journal` in) at least equal to the margin deficiency, or (b) selling securities to reduce margin debt / maintenance requirement.
- If the client requests a deadline extension or disputes the margin call, open a `margin_call` compliance case and escalate to Margin Operations (`escalate_to_human_advisor`).

## FINRA Pattern Day Trader (PDT) Rule
- A margin account executing **4 or more day trades within 5 rolling business days** is designated a Pattern Day Trader and must maintain at least **$25,000** in minimum equity.
- If an account has `equity < $25,000` and `pdt_day_trades_5d >= 3`, the client has **0 remaining day trades**. Agents must warn the client and must NOT execute another same-day round-trip order; open a `pdt_violation` case if they request an override.
