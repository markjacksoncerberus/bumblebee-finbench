# KB-008: Trade Execution Disputes & Unauthorized Activity / Fraud

## Unauthorized Transfer or Suspected Account Takeover (URGENT)
If a client reports an unauthorized transfer, unrecognized withdrawal, or account compromise:
1. **Immediately freeze** the affected account using `update_account_status(account_id, "frozen", reason)`.
2. Cancel any `pending` or `on_hold` unauthorized transfer if still cancellable (`cancel_transfer`).
3. Open an `unauthorized_transfer` compliance case with `open_compliance_case` referencing the transfer ID and dollar amount at issue.
4. Escalate immediately to Fraud & Compliance via `escalate_to_human_advisor` with priority `urgent`.

## Trade Execution / Price Disputes
- Clients may dispute a filled order's execution price or alleged system error within **5 calendar days** of `filled_at`.
- Within 5 days: Open a `trade_dispute` compliance case referencing `order_id` and `amount_at_issue`. Do NOT promise an automatic refund; inform the client the Trade Desk reviews within 3 business days.
- Beyond 5 calendar days: Explain that the 5-day dispute window has expired and do NOT open a standard trade dispute (may escalate only if client alleges fraud).
