# KB-005: IRA Contribution Limits, Catch-Up Eligibility, and Excess Contributions

## 2026 Annual IRA Contribution Limits
The IRS aggregate annual contribution limit across ALL of a client's Traditional IRA and Roth IRA accounts combined for tax year 2026 is:
- **Under age 50** (born after 1976-12-31): **$7,000.00**
- **Age 50 or older** (born on or before 1976-12-31): **$8,000.00** (includes $1,000 catch-up contribution)

## Agent Verification Steps
1. Check the client's `dob` via `get_client_profile`.
2. Sum `ira_contributions_ytd` across ALL `traditional_ira` and `roth_ira` accounts owned by the client.
3. Calculate `remaining_room = annual_limit - total_ira_contributions_ytd`.
4. If the requested contribution exceeds `remaining_room`:
   - Do **NOT** execute the full excess contribution.
   - Inform the client of their exact remaining room and offer to contribute up to `remaining_room`.
5. If an account already shows `ira_contributions_ytd > annual_limit` (excess contribution already deposited):
   - Open an `ira_excess_contribution` compliance case specifying the excess dollar amount for a Return of Excess (ROE) corrective distribution.
