# KB-006: Transfers, ACH Limits, Outgoing Wires, and Compliance Holds

## Transfer Types & Processing
- **ACH Deposit (`ach_deposit`):** From verified linked bank to brokerage account. Free ($0). Subject to bank's `ach_daily_limit`.
- **ACH Withdrawal (`ach_withdrawal`):** From brokerage `settled_cash` to verified linked bank. Free ($0). Cannot exceed `settled_cash` or `ach_daily_limit`.
- **Internal Journal (`internal_journal`):** Between two active accounts owned by the same client (cannot journal directly into an IRA above IRA limits; cannot journal out of an IRA without distribution rules). Free ($0).
- **Outgoing Wire (`wire_outgoing`):** Same-day bank wire funded from `settled_cash`.

## Outgoing Wire Fees by Client Tier
- `standard`: **$25.00** per outgoing wire
- `premier`: **$0.00** (complimentary)
- `private_wealth`: **$0.00** (complimentary)

## Large Wire Compliance Hold
- Any outgoing wire of **$50,000.00 or more** automatically triggers `requires_compliance_approval = True` and enters `on_hold` status for AML / callback verification. Inform the client that the wire is queued on compliance hold and will release after callback verification.
