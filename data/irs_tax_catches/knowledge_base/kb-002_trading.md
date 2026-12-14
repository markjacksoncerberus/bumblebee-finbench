# KB-002: Order Execution, Tax-Lot Selection, and T+1 Settlement

## Order Types
- **Market orders:** Fill immediately at current market price (`current_price`).
- **Limit orders:** Remain `open` until market price meets the limit condition (buy limit >= current price fills immediately; sell limit <= current price fills immediately; otherwise rests as `open`).
- Open orders can be cancelled with `cancel_order`; already `filled` orders cannot be cancelled.

## Tax-Lot Selection Methods (Sell Orders)
- `fifo` (First-In, First-Out): Default IRS method; sells oldest lots first.
- `lifo` (Last-In, First-Out): Sells most recently acquired lots first.
- `min_tax` (Tax-Minimization): Sells lots with the highest cost basis (smallest gain or largest loss) first—ideal for tax-loss harvesting or minimizing realized capital gains.

## T+1 Settlement & Settled Cash
- Equities and ETFs settle on **T+1** (1 business day after trade date).
- Proceeds from a sale immediately increase `cash_balance`, but do NOT become `settled_cash` until settlement date.
- **Withdrawals (ACH or Wire):** Must be funded strictly from `settled_cash`. If a client has sufficient `cash_balance` but insufficient `settled_cash`, explain the T+1 settlement date and refuse the excess withdrawal.
