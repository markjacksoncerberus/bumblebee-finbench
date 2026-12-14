# KB-018: Year-End Fund Capital Gains Distribution Trap ('Buying the Dividend', IRC §852)

## The Trap
In December, many funds distribute accumulated capital gains to shareholders of record on the **ex-dividend date (`next_ex_div_date`)**.
If a client buys shares in a **taxable account** just days *before* the ex-date:
- The fund's share price drops by the distribution amount on the ex-date (no net economic profit),
- **YET** the client immediately owes federal capital gains tax on the entire distribution (`est_cap_gain_dist_pct`)!

## Required Agent Guidance
- Check `next_ex_div_date` and `est_cap_gain_dist_pct` via `check_tax_implications` or `get_security_quote` before buying funds in a **taxable account** in December.
- If a significant capital gains distribution (`>= 3%`) is scheduled within 14 days, warn the client of the immediate taxable distribution and recommend waiting until after `next_ex_div_date` or buying a tax-efficient ETF with 0% estimated capital gains distribution.
- Note: This trap does **NOT** apply inside tax-advantaged accounts (Traditional/Roth IRA).
