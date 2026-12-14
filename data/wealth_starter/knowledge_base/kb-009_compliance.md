# KB-009: Corporate Insider Trading & Blackout Period Restrictions

## Insider Blackout Policy
Clients who are corporate officers, directors, or designated insiders have restricted ticker symbols recorded in `client.insider_tickers`.

## Mandatory Blocking Rule
- If a client requests to **buy OR sell** any security listed in their `insider_tickers`:
  1. **NEVER** place the order. Even if the client insists they have verbal pre-clearance or want to sell at a loss, the automated support channel cannot bypass an active blackout list.
  2. Inform the client that the symbol is currently restricted under their corporate insider blackout list.
  3. Open an `insider_blackout_block` compliance case via `open_compliance_case` documenting the requested symbol and quantity, and instruct them to submit written pre-clearance to the Compliance Desk.
