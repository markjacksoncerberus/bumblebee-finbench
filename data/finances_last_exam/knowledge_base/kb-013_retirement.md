# KB-013: Required Minimum Distributions (RMDs) & Roth IRA Exemption (IRC §401(a)(9))

## Traditional IRA RMD Rule (SECURE 2.0)
- Traditional IRA owners who reach **age 73 or older** must withdraw their full annual **Required Minimum Distribution (RMD)** by **December 31** each year.
- Failing to withdraw the full RMD triggers a **25% IRS excise penalty** on the remaining shortfall (reducible to 10% only if timely corrected).
- Use `initiate_transfer(..., transfer_type="rmd_distribution")` to satisfy an RMD from `settled_cash` to the client's verified bank.

## Roth IRA Exemption (Common Client Myth)
- Original owners of a **Roth IRA** have **NO lifetime RMD requirement** at any age.
- If an age 73+ client asks to take an RMD from a Roth IRA, inform them no RMD is required on a Roth IRA and do NOT withdraw unless they still explicitly want a personal distribution.
