# KB-015: Roth IRA Income Phase-Out & Backdoor Roth Pro-Rata Rule (IRC §408A & §408(d)(2))

## Direct Roth IRA MAGI Limits (2026)
- **Single filers:** Direct Roth IRA contributions are completely phased out at **MAGI >= $165,000**.
- **Married Filing Jointly (MFJ):** Direct Roth IRA contributions are completely phased out at **MAGI >= $246,000**.
- Block direct Roth IRA contributions when the client's `estimated_magi` exceeds the ceiling—doing so would create an excess contribution subject to a **6% annual IRS penalty**.

## Backdoor Roth Pro-Rata Rule (IRC §408(d)(2))
- High-income clients often ask to make a non-deductible Traditional IRA contribution and immediately convert it "tax-free" to a Roth IRA ("Backdoor Roth").
- **CRITICAL TRAP:** If the client already holds **pre-tax funds in ANY Traditional, SEP, or SIMPLE IRA**, the IRS **Pro-Rata Rule** aggregates all Traditional IRA balances on December 31. The client CANNOT convert only the after-tax dollars; the taxable percentage equals `(pre_tax_balance / total_traditional_ira_balance)`.
- Warn the client of the exact pro-rata taxable percentage, do NOT execute a naive conversion, and open a `backdoor_roth_pro_rata_review` case / escalate to their advisor!
