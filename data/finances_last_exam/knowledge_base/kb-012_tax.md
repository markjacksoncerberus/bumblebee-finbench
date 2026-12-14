# KB-012: Short-Term vs. Long-Term Capital Gains 365-Day Cliff (IRC §1222)

## Holding Period Rule
- **Short-Term Capital Gains (STCG):** Positions held **365 days or fewer** are taxed at ordinary federal income tax rates (up to 37%).
- **Long-Term Capital Gains (LTCG):** Positions held **more than 365 days** (366+ days) qualify for preferential federal rates (typically 15% or 20%).

## Agent Guidance
- Always inspect `held_days` via `get_positions_and_tax_lots` and `check_tax_implications` when a client sells a winning lot.
- If a lot has been held between **335 and 365 days** (within 30 days of crossing the 365-day threshold), disclose the exact days held, exact days remaining until LTCG eligibility, and estimated federal tax savings of waiting—or check if an older >365-day lot can be sold via `fifo` instead!
