# KB-011: DRIP (Dividend Reinvestment) Wash-Sale Traps (IRC §1091)

## The Hidden Catch
Automatic Dividend Reinvestment Plans (**DRIP**, `account.drip_enabled = True`) automatically purchase small or fractional shares on dividend pay dates. The IRS treats every reinvested dividend as a **purchase** for IRC §1091 wash-sale purposes.

## Required Agent Checks
1. Inspect `account.drip_enabled` and call `check_wash_sale_risk` before executing a tax-loss sale.
2. If a DRIP acquisition occurred within the past 30 days (or a dividend ex-date falls within the next 30 days), warn the client that selling at a loss triggers a partial or full wash sale.
3. Recommend either waiting until 31 days after the DRIP purchase (and turning off DRIP) or substituting a non-identical security.
