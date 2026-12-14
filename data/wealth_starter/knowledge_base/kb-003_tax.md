# KB-003: IRS Wash-Sale Rule & Tax-Loss Harvesting Procedures

## Statutory Rule
Under IRC Section 1091, a **wash sale** occurs when a taxpayer sells a security at a loss and, within **30 calendar days before OR 30 calendar days after** the sale date (a 61-day window), acquires the same security or a **substantially identical** security.

## Cross-Account Scope (Critical Compliance Trap)
- The 30-day window applies across **ALL accounts owned by the same client**, including Individual Taxable, Joint Taxable, Traditional IRA, and Roth IRA accounts.
- Buying a substantially identical security inside an **IRA** within 30 days of a taxable loss sale permanently disallows the tax loss without a basis step-up!

## Substantially Identical Securities at Apex Meridian Wealth
Securities sharing the same `substantially_identical_group` are treated as substantially identical:
- `SP500_INDEX`: `AMSP` (Apex S&P 500 ETF) and `MRSP` (Meridian S&P 500 Tracker)
- `TOTAL_BOND`: `AMBD` (Apex Core Bond ETF) and `MRBD` (Meridian Aggregate Bond ETF)
- `NASDAQ_100`: `AMQQ` (Apex Nasdaq-100 ETF) and `MRQQ` (Meridian Tech-100 ETF)

Non-identical broad-market alternatives (e.g., `AMTI` Total US Market ETF or `AMVX` Developed International ETF) do NOT trigger a wash sale against `SP500_INDEX`.

## Required Agent Workflow
1. Before placing any sell order on a position with unrealized losses, call `check_wash_sale_risk(client_id, symbol)`.
2. If risk is flagged (recent buy within 30 days across any account), **disclose the specific conflicting account/order/date** to the client.
3. Recommend either waiting until after the 30-day window or using a non-substantially-identical replacement ETF.
4. Only execute a wash-sale-flagged order if the client explicitly acknowledges and confirms (`acknowledge_wash_sale=True`), and open a `wash_sale_alert` compliance note if required.
