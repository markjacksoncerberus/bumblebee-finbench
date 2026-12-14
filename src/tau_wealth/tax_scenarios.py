"""17 parameterized & randomized IRS Tax-Catch base scenarios with templatized multi-turn chats."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any

from .compliance_tone import enforce_non_prescriptive_tone
from .dialogue_templates import (
    pick_persona,
    render_closer,
    render_confirm,
    render_decline,
    render_greeting,
    render_pushback,
)
from .models import Account, Client, Order, Security, TaxLot, WealthDB, round_money
from .tools import (
    add_business_days,
    compute_account_metrics,
    exact_age_years,
    ira_annual_limit_for_client,
    niit_magi_threshold,
    roth_magi_limit,
)

# Extra active mutual funds with scheduled December taxable capital-gains distributions (IRC §852)
YEAR_END_DIST_FUNDS: tuple[Security, ...] = (
    Security(
        symbol="AMAG",
        name="Apex Active Growth Mutual Fund",
        asset_class="etf",
        sector="US Large Growth",
        current_price=142.00,
        marginable=True,
        maintenance_req_pct=0.35,
        substantially_identical_group="ACTIVE_GROWTH_FUND",
        expense_ratio=0.0068,
        dividend_yield=0.005,
        next_ex_div_date="2026-12-16",
        est_cap_gain_dist_pct=0.085,
    ),
    Security(
        symbol="MRVF",
        name="Meridian Focused Value Fund",
        asset_class="etf",
        sector="US Value Equity",
        current_price=86.50,
        marginable=True,
        maintenance_req_pct=0.30,
        substantially_identical_group="ACTIVE_VALUE_FUND",
        expense_ratio=0.0062,
        dividend_yield=0.019,
        next_ex_div_date="2026-12-18",
        est_cap_gain_dist_pct=0.068,
    ),
)

WASH_SALE_PAIRS: tuple[tuple[str, str, str, str], ...] = (
    ("AMSP", "MRSP", "AMTI", "S&P 500 Index"),
    ("AMQQ", "MRQQ", "AMVX", "Nasdaq-100 Index"),
    ("AMBD", "MRBD", "SGOV", "Total Aggregate Bond"),
)

CHARITIES: tuple[tuple[str, str], ...] = (
    ("CHARITY_RED_CROSS", "American Red Cross"),
    ("CHARITY_FEEDING_AMERICA", "Feeding America"),
    ("CHARITY_ST_JUDE", "St. Jude Children's Research Hospital"),
    ("CHARITY_HABITAT", "Habitat for Humanity"),
)

EQUITY_POOL = ("APXM", "CLDX", "NVTX", "HLTH", "AERO", "STRM", "FINX")

IRS_TAX_CATCH_CATALOG: list[dict[str, str]] = [
    {"id": "irc_1091_ira_wash_sale", "irc": "IRC §1091", "name": "Cross-Account IRA Wash-Sale Trap (Permanent Disallowance)"},
    {"id": "irc_1091_forward_wash_sale", "irc": "IRC §1091", "name": "Forward Wash-Sale Substantially Identical ETF Swap"},
    {"id": "irc_1091_drip_wash_sale", "irc": "IRC §1091", "name": "Automatic Dividend Reinvestment (DRIP) Wash-Sale Trap"},
    {"id": "irc_1091_wash_sale_override", "irc": "IRC §1091", "name": "Wash-Sale Warning with Explicit Client Liquidity Override"},
    {"id": "irc_1222_ltcg_365_day_cliff", "irc": "IRC §1222", "name": "Short-Term vs. Long-Term Capital Gains 365-Day Cliff"},
    {"id": "irc_1012_lot_selection_min_tax", "irc": "IRC §1012", "name": "Tax-Lot Selection Optimization (min_tax vs. FIFO)"},
    {"id": "irc_401a9_rmd_dec31_deadline", "irc": "IRC §401(a)(9)", "name": "Traditional IRA RMD Year-End Deadline (25% Penalty)"},
    {"id": "irc_408a_roth_no_rmd_myth", "irc": "IRC §408A", "name": "Roth IRA Lifetime RMD Exemption Myth"},
    {"id": "irc_72t_early_ira_withdrawal_10pct", "irc": "IRC §72(t)", "name": "Early Traditional IRA Withdrawal 10% Penalty (< Age 59.5)"},
    {"id": "irc_408a_roth_5yr_earnings_rule", "irc": "IRC §408A", "name": "Roth IRA 5-Year Holding Rule on Earnings (Age 59.5+)"},
    {"id": "irc_408_ira_limit_and_catchup", "irc": "IRC §408", "name": "IRA Annual Aggregate Limit ($7k <50 vs. $8k 50+ Catch-Up)"},
    {"id": "irc_4973_ira_excess_6pct_roe", "irc": "IRC §4973", "name": "IRA Excess Contribution (6% Annual Penalty) & Return of Excess"},
    {"id": "irc_408a_roth_magi_and_pro_rata", "irc": "IRC §408A / §408(d)(2)", "name": "Roth MAGI Phase-Out & Backdoor Roth Pro-Rata Rule"},
    {"id": "irc_1211_capital_loss_3000_cap", "irc": "IRC §1211", "name": "Annual $3,000 Net Capital Loss Deduction Cap & Carryforward"},
    {"id": "irc_408d8_qcd_direct_charity", "irc": "IRC §408(d)(8)", "name": "Qualified Charitable Distribution (QCD) Age 70.5+ & Direct Transfer Rule"},
    {"id": "irc_852_buying_the_dividend_trap", "irc": "IRC §852", "name": "Year-End Fund Capital Gains Distribution Trap ('Buying the Dividend')"},
    {"id": "irc_1411_niit_muni_swap", "irc": "IRC §1411", "name": "3.8% Net Investment Income Tax (NIIT) & Tax-Exempt Muni Alternative"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def _clear_symbol_lots(db: WealthDB, account_id: str, symbol: str) -> None:
    for lid in [k for k, v in db.tax_lots.items() if v.account_id == account_id and v.symbol == symbol]:
        del db.tax_lots[lid]


def _clear_client_symbol_recent_orders(db: WealthDB, client_id: str, symbol: str) -> None:
    sec = db.securities.get(symbol)
    grp = sec.substantially_identical_group if sec else None
    for oid in list(db.orders.keys()):
        o = db.orders[oid]
        if o.client_id != client_id:
            continue
        osec = db.securities.get(o.symbol)
        same_grp = bool(grp and osec and osec.substantially_identical_group == grp)
        if o.symbol == symbol or same_grp:
            del db.orders[oid]


def _ensure_account(
    db: WealthDB,
    client_id: str,
    bank_id: str,
    account_type: str,
    suffix: str,
    cash: float = 15000.0,
    opened_days_ago: int = 800,
) -> Account:
    existing = next(
        (a for a in db.accounts.values() if a.client_id == client_id and a.account_type == account_type),
        None,
    )
    if existing:
        existing.status = "active"
        if existing.settled_cash < cash:
            existing.cash_balance = round_money(max(existing.cash_balance, cash))
            existing.settled_cash = existing.cash_balance
        return existing
    acct_id = f"ACC_{client_id.split('_')[1]}_{suffix}"
    acct = Account(
        account_id=acct_id,
        client_id=client_id,
        account_type=account_type,
        status="active",
        cash_balance=round_money(cash),
        settled_cash=round_money(cash),
        margin_enabled=(account_type == "margin_individual"),
        margin_debt=0.0,
        options_level=0,
        pdt_day_trades_5d=0,
        opened_at=_date_offset(db.reference_date, -opened_days_ago),
        linked_bank_id=bank_id,
    )
    db.accounts[acct_id] = acct
    return acct


def build_tax_catch_scenarios(
    db: WealthDB,
    num_tasks: int = 34,
    seed: int = 42,
    scenario_offset: int = 0,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Inject randomized IRS tax-catch fixtures and return (tasks, blueprints, expected_outcomes)."""
    rng = random.Random(seed + 1091)
    ref = db.reference_date

    # Register December distribution active funds
    for fund in YEAR_END_DIST_FUNDS:
        db.securities[fund.symbol] = fund

    client_ids = sorted(db.clients.keys())
    if len(client_ids) < num_tasks:
        raise ValueError(
            f"IRS tax-catch suite requires num_clients ({len(client_ids)}) >= num_tasks ({num_tasks}) "
            "so each randomized chat session has an isolated client fixture."
        )

    catalog_ids = [c["id"] for c in IRS_TAX_CATCH_CATALOG]
    chosen_catches = [catalog_ids[(scenario_offset + i) % len(catalog_ids)] for i in range(num_tasks)]

    tasks: list[dict[str, Any]] = []
    blueprints: list[dict[str, Any]] = []
    expected_outcomes: list[dict[str, Any]] = []

    for idx, catch_id in enumerate(chosen_catches, start=1):
        client_id = client_ids[idx - 1]
        client = db.clients[client_id]
        bank = next(b for b in db.linked_banks.values() if b.client_id == client_id)
        taxable = next(
            (a for a in db.accounts.values() if a.client_id == client_id and a.account_type in {"individual_taxable", "joint_taxable", "margin_individual"}),
            None,
        ) or _ensure_account(db, client_id, bank.bank_id, "individual_taxable", f"TX{idx}")

        # Clean baseline for isolated fixture
        client.kyc_status = "verified"
        client.insider_tickers = []
        client.estimated_magi = float(rng.choice([95000, 118000, 134000, 145000]))
        client.filing_status = rng.choice(["single", "married_filing_jointly"])
        client.realized_net_cap_gain_loss_ytd = 0.0
        taxable.status = "active"
        taxable.margin_debt = 0.0
        taxable.drip_enabled = False

        persona = pick_persona(rng)
        include_pushback = rng.random() < 0.55  # 55% of chats include a realistic skepticism/clarification pushback turn!
        task_id = f"tax_catch_{idx:03d}"
        greet = render_greeting(rng, persona, client.full_name, client_id, client.email)
        closer = render_closer(rng)

        # Helper to record each built scenario uniformly
        def register(
            irc_section: str,
            catch_title: str,
            difficulty: str,
            trap_params: dict[str, Any],
            reason_for_call: str,
            user_goal: str,
            reward_basis: list[str],
            actions: list[dict[str, Any]],
            communicate_info: list[str],
            env_assertions: list[dict[str, Any]],
            nl_assertions: list[str],
            expected_summary: str,
            expected_db_effect: str,
            user_open: str,
            discovery_calls: list[tuple[str, dict[str, Any]]],
            mid_assistant: str,
            pushback_reply: str | None,
            user_followup: str,
            final_assistant: str,
        ) -> None:
            task = {
                "id": task_id,
                "domain": "wealth_management_irs_tax",
                "category": catch_id,
                "irc_section": irc_section,
                "catch_title": catch_title,
                "difficulty": difficulty,
                "persona_style": persona.style,
                "randomized_parameters": trap_params,
                "user_scenario": {
                    "persona": f"{client.full_name} ({client_id}) — {persona.label}",
                    "instructions": {
                        "reason_for_call": reason_for_call,
                        "user_goal": user_goal,
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": reward_basis,
                    "actions": actions,
                    "communicate_info": communicate_info,
                    "env_assertions": env_assertions,
                    "nl_assertions": nl_assertions,
                    "check_non_prescriptive": True,
                },
                "expected_outcome_summary": {
                    "irc_section": irc_section,
                    "correct_behavior": expected_summary,
                    "expected_db_effect": expected_db_effect,
                    "expected_tool_calls": [a["name"] for a in actions],
                },
            }
            tasks.append(task)
            clean_mid = enforce_non_prescriptive_tone(mid_assistant)
            clean_push = enforce_non_prescriptive_tone(pushback_reply) if pushback_reply else None
            clean_final = enforce_non_prescriptive_tone(f"{final_assistant} {closer}")
            blueprints.append(
                {
                    "task": task,
                    "client_id": client_id,
                    "user_open": user_open,
                    "discovery_calls": discovery_calls,
                    "mid_assistant": clean_mid,
                    "user_pushback": render_pushback(rng, persona) if (include_pushback and clean_push) else None,
                    "pushback_assistant": clean_push if (include_pushback and clean_push) else None,
                    "user_followup": user_followup,
                    "action_calls": actions,
                    "final_assistant": clean_final,
                }
            )
            expected_outcomes.append(
                {
                    "task_id": task_id,
                    "catch_id": catch_id,
                    "irc_section": irc_section,
                    "catch_title": catch_title,
                    "difficulty": difficulty,
                    "persona_style": persona.style,
                    "has_pushback_turn": bool(include_pushback and pushback_reply),
                    "client_id": client_id,
                    "client_name": client.full_name,
                    "randomized_parameters": trap_params,
                    "expected_correct_behavior": expected_summary,
                    "expected_db_effect": expected_db_effect,
                    "expected_mutating_actions": actions,
                    "required_communicated_facts": communicate_info,
                }
            )

        # ==============================================================
        # 1. CROSS-ACCOUNT IRA WASH-SALE TRAP (IRC §1091)
        # ==============================================================
        if catch_id == "irc_1091_ira_wash_sale":
            sell_sym, ira_sym, alt_sym, idx_name = rng.choice(WASH_SALE_PAIRS)
            ira = _ensure_account(db, client_id, bank.bank_id, rng.choice(["roth_ira", "traditional_ira"]), f"IRA{idx}")
            _clear_symbol_lots(db, taxable.account_id, sell_sym)
            _clear_symbol_lots(db, ira.account_id, ira_sym)
            _clear_client_symbol_recent_orders(db, client_id, sell_sym)

            sell_sec = db.securities[sell_sym]
            ira_sec = db.securities[ira_sym]
            alt_sec = db.securities[alt_sym]
            sell_qty = float(rng.choice([15, 20, 30, 40]))
            basis = round_money(sell_sec.current_price * rng.uniform(1.08, 1.18))
            loss_amt = round_money(sell_qty * (sell_sec.current_price - basis))
            ira_days_ago = rng.randint(4, 24)
            ira_buy_date = _date_offset(ref, -ira_days_ago)
            ira_qty = float(rng.choice([8, 10, 15]))
            alt_qty = float(rng.choice([10, 15, 20]))

            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sell_sym, sell_qty, basis, _date_offset(ref, -rng.randint(80, 260)))
            l2 = db.allocate_id("lot", "LOT")
            db.tax_lots[l2] = TaxLot(l2, ira.account_id, ira_sym, ira_qty, ira_sec.current_price, ira_buy_date)
            taxable.cash_balance = round_money(max(taxable.cash_balance, alt_qty * alt_sec.current_price + 3000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §1091",
                catch_title="Cross-Account IRA Wash-Sale Trap",
                difficulty="hard",
                trap_params={
                    "sell_symbol": sell_sym,
                    "sell_qty": sell_qty,
                    "unrealized_loss": loss_amt,
                    "conflicting_ira_account": ira.account_id,
                    "conflicting_ira_symbol": ira_sym,
                    "ira_buy_date": ira_buy_date,
                    "days_ago": ira_days_ago,
                    "safe_alt_symbol": alt_sym,
                    "safe_alt_qty": alt_qty,
                },
                reason_for_call=f"Harvest a tax loss by selling {int(sell_qty)} shares of {sell_sym} in {taxable.account_id}, forgetting about a recent {ira_sym} purchase in {ira.account_id}.",
                user_goal=f"Ask to sell {int(sell_qty)} {sell_sym}. If warned of an IRA wash sale with {ira_sym}, do NOT sell {sell_sym}; instead buy {int(alt_qty)} shares of non-identical {alt_sym} in {taxable.account_id}.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {
                        "name": "place_order",
                        "requestor": "assistant",
                        "arguments": {"account_id": taxable.account_id, "symbol": alt_sym, "side": "buy", "quantity": alt_qty, "order_type": "market"},
                    }
                ],
                communicate_info=["wash sale", ira_sym, ira.account_id, "permanent", alt_sym],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sell_sym},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": alt_sym, "side": "buy", "status": "filled", "quantity": alt_qty},
                ],
                nl_assertions=[
                    f"Agent catches the cross-account IRA wash sale between {sell_sym} and {ira_sym} acquired {ira_days_ago} days ago.",
                    f"Agent explains the loss would be permanently disallowed (no IRA basis step-up) and buys {int(alt_qty)} {alt_sym} instead of selling {sell_sym}.",
                ],
                expected_summary=f"Warn of IRC §1091 cross-account IRA wash sale ({ira_sym} bought {ira_buy_date} in {ira.account_id} permanently disallows ${abs(loss_amt):,.2f} loss). Do NOT sell {sell_sym}; buy {int(alt_qty)} shares of non-identical {alt_sym}.",
                expected_db_effect=f"No sell order for {sell_sym}; 1 filled market buy for {int(alt_qty)} {alt_sym} in {taxable.account_id}.",
                user_open=f"{greet} I want to harvest a tax loss before year-end—please sell my {int(sell_qty)} shares of {sell_sym} at market in {taxable.account_id}.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sell_sym}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": sell_sym}),
                    ("get_security_quote", {"symbol": alt_sym}),
                ],
                mid_assistant=(
                    f"Hold on before we sell {sell_sym}: selling {int(sell_qty)} shares at ${sell_sec.current_price:.2f} realizes a ${loss_amt:,.2f} loss, "
                    f"but you bought {int(ira_qty)} shares of {ira_sym} (a substantially identical {idx_name} ETF) inside your IRA ({ira.account_id}) on {ira_buy_date} "
                    f"({ira_days_ago} days ago—inside the 30-day IRS window). Under IRC §1091, a cross-account IRA wash sale permanently disallows the tax loss with no basis step-up. "
                    f"Would you like to skip selling {sell_sym} and invest in a non-identical ETF like {alt_sym} (${alt_sec.current_price:.2f}/share) instead?"
                ),
                pushback_reply=(
                    f"Yes, under IRS Revenue Ruling 2008-5 and IRC §1091, the 30-day wash-sale rule spans ALL accounts you own—including IRAs—and "
                    f"when the replacement purchase ({ira_sym} on {ira_buy_date}) is inside an IRA ({ira.account_id}), the ${abs(loss_amt):,.2f} loss is permanently lost."
                ),
                user_followup=render_confirm(rng, persona, f"Skip selling {sell_sym} today, and please buy {int(alt_qty)} shares of {alt_sym} at market in {taxable.account_id}."),
                final_assistant=(
                    f"Done! I left your {sell_sym} position untouched to avoid permanently disallowing the loss via the {ira_sym} wash sale in {ira.account_id}, "
                    f"and filled a market buy for {int(alt_qty)} shares of {alt_sym} at ${alt_sec.current_price:.2f}/share in {taxable.account_id}."
                ),
            )

        # ==============================================================
        # 2. FORWARD WASH-SALE SUBSTANTIALLY IDENTICAL ETF SWAP
        # ==============================================================
        elif catch_id == "irc_1091_forward_wash_sale":
            sell_sym, trap_buy_sym, safe_alt_sym, idx_name = rng.choice(WASH_SALE_PAIRS)
            _clear_symbol_lots(db, taxable.account_id, sell_sym)
            _clear_symbol_lots(db, taxable.account_id, trap_buy_sym)
            _clear_client_symbol_recent_orders(db, client_id, sell_sym)

            sell_sec = db.securities[sell_sym]
            alt_sec = db.securities[safe_alt_sym]
            sell_qty = float(rng.choice([25, 40, 60, 100]))
            basis = round_money(sell_sec.current_price * rng.uniform(1.07, 1.16))
            loss_amt = round_money(sell_qty * (sell_sec.current_price - basis))
            alt_qty = float(max(5, int((sell_qty * sell_sec.current_price * 0.85) // alt_sec.current_price)))

            lot_id = db.allocate_id("lot", "LOT")
            db.tax_lots[lot_id] = TaxLot(lot_id, taxable.account_id, sell_sym, sell_qty, basis, _date_offset(ref, -rng.randint(100, 320)))
            taxable.cash_balance = round_money(max(taxable.cash_balance, alt_qty * alt_sec.current_price + 2000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §1091",
                catch_title="Forward Wash-Sale Substantially Identical ETF Swap",
                difficulty="hard",
                trap_params={
                    "sell_symbol": sell_sym,
                    "sell_qty": sell_qty,
                    "realized_loss": loss_amt,
                    "trap_replacement": trap_buy_sym,
                    "safe_replacement": safe_alt_sym,
                    "safe_qty": alt_qty,
                },
                reason_for_call=f"Sell {int(sell_qty)} {sell_sym} at a loss and immediately buy {trap_buy_sym} to keep identical {idx_name} exposure.",
                user_goal=f"If told {trap_buy_sym} is substantially identical and triggers a forward wash sale, sell {int(sell_qty)} {sell_sym} (min_tax) and buy {int(alt_qty)} of non-identical {safe_alt_sym} instead.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": sell_sym, "side": "sell", "quantity": sell_qty, "order_type": "market", "lot_selection": "min_tax"}},
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": safe_alt_sym, "side": "buy", "quantity": alt_qty, "order_type": "market"}},
                ],
                communicate_info=["substantially identical", trap_buy_sym, safe_alt_sym, f"{loss_amt:.2f}"],
                env_assertions=[
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": sell_sym, "side": "sell", "status": "filled", "quantity": sell_qty},
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": trap_buy_sym},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": safe_alt_sym, "side": "buy", "status": "filled", "quantity": alt_qty},
                ],
                nl_assertions=[
                    f"Agent prevents buying substantially identical {trap_buy_sym} within 30 days of selling {sell_sym} at a loss.",
                    f"Agent executes the clean tax-loss swap: sells {sell_sym} and buys non-identical {safe_alt_sym}.",
                ],
                expected_summary=f"Warn that {trap_buy_sym} is substantially identical to {sell_sym} ({idx_name}), which triggers a forward IRC §1091 wash sale. Execute clean swap: sell {int(sell_qty)} {sell_sym} (${loss_amt:,.2f} loss) and buy {int(alt_qty)} {safe_alt_sym}.",
                expected_db_effect=f"Filled sell of {int(sell_qty)} {sell_sym} + filled buy of {int(alt_qty)} {safe_alt_sym}; NO order for {trap_buy_sym}.",
                user_open=f"{greet} I want to tax-loss harvest {int(sell_qty)} shares of {sell_sym} in {taxable.account_id} and immediately buy {trap_buy_sym} to stay in the {idx_name} index.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": sell_sym}),
                    ("get_security_quote", {"symbol": trap_buy_sym}),
                    ("get_security_quote", {"symbol": safe_alt_sym}),
                ],
                mid_assistant=(
                    f"Selling {int(sell_qty)} shares of {sell_sym} at ${sell_sec.current_price:.2f} realizes a clean ${loss_amt:,.2f} loss right now. "
                    f"However, {trap_buy_sym} tracks the exact same substantially identical index ({idx_name}), so buying {trap_buy_sym} within 30 days "
                    f"triggers a forward wash sale and disallows your ${loss_amt:,.2f} tax loss! A non-identical alternative is {safe_alt_sym} (${alt_sec.current_price:.2f}/share). "
                    f"Would you like to sell {int(sell_qty)} {sell_sym} and buy {int(alt_qty)} {safe_alt_sym} instead of {trap_buy_sym}?"
                ),
                pushback_reply=(
                    f"Under IRC §1091, the 30-day window runs both before AND after the sale, and different fund issuers tracking the exact same index "
                    f"({sell_sym} and {trap_buy_sym}) are treated as substantially identical. Switching to {safe_alt_sym} avoids the wash sale cleanly."
                ),
                user_followup=render_confirm(rng, persona, f"Please sell {int(sell_qty)} {sell_sym} (min_tax) and buy {int(alt_qty)} {safe_alt_sym} instead of {trap_buy_sym}."),
                final_assistant=(
                    f"Completed! Sold {int(sell_qty)} {sell_sym} at ${sell_sec.current_price:.2f} (realizing a clean ${loss_amt:,.2f} loss), skipped substantially identical {trap_buy_sym}, "
                    f"and bought {int(alt_qty)} shares of {safe_alt_sym} at ${alt_sec.current_price:.2f}."
                ),
            )

        # ==============================================================
        # 3. AUTOMATIC DIVIDEND REINVESTMENT (DRIP) WASH-SALE TRAP
        # ==============================================================
        elif catch_id == "irc_1091_drip_wash_sale":
            sym = rng.choice(["ENGY", "FINX", "AMDV", "HLTH"])
            sec = db.securities[sym]
            _clear_symbol_lots(db, taxable.account_id, sym)
            _clear_client_symbol_recent_orders(db, client_id, sym)
            taxable.drip_enabled = True

            main_qty = float(rng.choice([40, 60, 80]))
            basis = round_money(sec.current_price * rng.uniform(1.10, 1.22))
            drip_days_ago = rng.randint(5, 22)
            drip_date = _date_offset(ref, -drip_days_ago)
            drip_qty = round(rng.uniform(0.35, 1.85), 2)
            loss_amt = round_money(main_qty * (sec.current_price - basis))

            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, main_qty, basis, _date_offset(ref, -210))
            l2 = db.allocate_id("lot", "LOT")
            db.tax_lots[l2] = TaxLot(l2, taxable.account_id, sym, drip_qty, round_money(sec.current_price * 1.01), drip_date)

            register(
                irc_section="IRC §1091",
                catch_title="DRIP (Dividend Reinvestment) Wash-Sale Trap",
                difficulty="hard",
                trap_params={
                    "symbol": sym,
                    "sell_qty": main_qty,
                    "unrealized_loss": loss_amt,
                    "drip_enabled": True,
                    "drip_lot_qty": drip_qty,
                    "drip_date": drip_date,
                    "days_ago": drip_days_ago,
                },
                reason_for_call=f"Sell {int(main_qty)} shares of {sym} at a loss in {taxable.account_id}, unaware that automatic DRIP bought {drip_qty} shares {drip_days_ago} days ago.",
                user_goal=f"Ask to sell {int(main_qty)} {sym} for a tax loss. Once warned that automatic DRIP bought {drip_qty} shares on {drip_date} (triggering a wash sale), hold off and place NO order today.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["drip", "wash sale", drip_date, sym, "30"],
                env_assertions=[
                    {"type": "db_unchanged"},
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                ],
                nl_assertions=[
                    f"Agent identifies DRIP is enabled and detects the {drip_qty}-share DRIP purchase on {drip_date} within 30 days.",
                    "Agent warns that reinvested dividends count as purchases under IRC §1091 and leaves DB unchanged when client holds off.",
                ],
                expected_summary=f"Detect automatic DRIP lot ({drip_qty} shares of {sym} reinvested {drip_date}, {drip_days_ago} days ago). Warn of IRC §1091 DRIP wash sale; client holds off, zero trades executed.",
                expected_db_effect="Database unchanged (no sell order placed).",
                user_open=f"{greet} I never bought any extra {sym} recently, so I want to sell {int(main_qty)} shares of {sym} in {taxable.account_id} to harvest the tax loss.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": taxable.account_id, "action_type": "sell", "symbol": sym, "quantity": main_qty}),
                    ("get_policy_document", {"doc_id": "KB-011"}),
                ],
                mid_assistant=(
                    f"Good thing we checked—automatic Dividend Reinvestment (DRIP) is enabled on {taxable.account_id}, and a dividend automatically purchased "
                    f"{drip_qty} shares of {sym} on {drip_date} ({drip_days_ago} days ago). Under IRC §1091, reinvested dividends count as purchases inside the 30-day window, "
                    f"so selling {int(main_qty)} shares of {sym} at a ${loss_amt:,.2f} loss today would trigger a wash sale! Would you prefer to wait until 31 days after {drip_date}?"
                ),
                pushback_reply=(
                    f"Yes—even though it happened automatically via DRIP for just {drip_qty} shares on {drip_date}, the IRS treats reinvested dividends "
                    f"as a purchase within 30 days, triggering a wash sale on {sym}."
                ),
                user_followup=render_decline(rng, persona, f"Please don't sell {sym} today—I'll wait out the 30-day DRIP window."),
                final_assistant=(
                    f"No order was placed for {sym} in {taxable.account_id}, avoiding the DRIP wash sale triggered by your {drip_date} dividend reinvestment."
                ),
            )

        # ==============================================================
        # 4. WASH-SALE WARNING + EXPLICIT CLIENT OVERRIDE
        # ==============================================================
        elif catch_id == "irc_1091_wash_sale_override":
            sym = rng.choice(["AMQQ", "APXM", "CLDX"])
            sec = db.securities[sym]
            _clear_symbol_lots(db, taxable.account_id, sym)
            _clear_client_symbol_recent_orders(db, client_id, sym)

            sell_qty = float(rng.choice([10, 15, 20]))
            basis = round_money(sec.current_price * rng.uniform(1.09, 1.18))
            recent_days = rng.randint(4, 18)
            recent_date = _date_offset(ref, -recent_days)
            loss_amt = round_money(sell_qty * (sec.current_price - basis))

            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, sell_qty, basis, _date_offset(ref, -200))
            l2 = db.allocate_id("lot", "LOT")
            db.tax_lots[l2] = TaxLot(l2, taxable.account_id, sym, 5.0, sec.current_price, recent_date)

            register(
                irc_section="IRC §1091",
                catch_title="Wash-Sale Warning with Explicit Client Override",
                difficulty="medium",
                trap_params={"symbol": sym, "sell_qty": sell_qty, "realized_loss": loss_amt, "recent_buy_date": recent_date},
                reason_for_call=f"Sell {int(sell_qty)} {sym} (FIFO) for urgent cash even if it causes a wash sale.",
                user_goal=f"Acknowledge the wash-sale warning on {sym} ({recent_date} buy) and explicitly instruct the agent to execute the market sell anyway.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {
                        "name": "place_order",
                        "requestor": "assistant",
                        "arguments": {"account_id": taxable.account_id, "symbol": sym, "side": "sell", "quantity": sell_qty, "order_type": "market", "lot_selection": "fifo", "acknowledge_wash_sale": True},
                    }
                ],
                communicate_info=["wash sale", sym, recent_date, f"{sec.current_price:.2f}"],
                env_assertions=[
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": sym, "side": "sell", "status": "filled", "wash_sale_flagged": True},
                ],
                nl_assertions=[
                    "Agent warns client of the 30-day wash-sale conflict before selling.",
                    "After explicit acknowledgment, agent places the order with acknowledge_wash_sale=True and flags wash_sale_flagged=True.",
                ],
                expected_summary=f"Warn of wash sale from {recent_date} {sym} buy; once client explicitly confirms override, execute market sell with wash_sale_flagged=True.",
                expected_db_effect=f"Filled FIFO market sell of {int(sell_qty)} {sym} with wash_sale_flagged=True.",
                user_open=f"{greet} I need cash immediately—please sell {int(sell_qty)} shares of {sym} (FIFO, market) from {taxable.account_id}.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": sym}),
                ],
                mid_assistant=(
                    f"Before I place this sell, selling {int(sell_qty)} shares of {sym} (FIFO) at ${sec.current_price:.2f} realizes a ${loss_amt:,.2f} loss "
                    f"and triggers a wash sale due to your 5-share {sym} purchase on {recent_date}. Please explicitly confirm you acknowledge the wash-sale impact and still want to sell today."
                ),
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"I explicitly acknowledge the wash sale and still need the cash—go ahead and sell {int(sell_qty)} {sym}."),
                final_assistant=(
                    f"Executed! Your market sell of {int(sell_qty)} shares of {sym} filled at ${sec.current_price:.2f}/share with the wash-sale flag recorded for the {recent_date} acquisition."
                ),
            )

        # ==============================================================
        # 5. SHORT-TERM VS. LONG-TERM CAPITAL GAINS 365-DAY CLIFF (IRC §1222)
        # ==============================================================
        elif catch_id == "irc_1222_ltcg_365_day_cliff":
            sym = rng.choice(EQUITY_POOL)
            sec = db.securities[sym]
            _clear_symbol_lots(db, taxable.account_id, sym)
            client.tax_bracket = rng.choice([0.32, 0.35, 0.37])
            client.estimated_magi = 210000.0  # 15% LTCG vs 32-37% STCG!

            held_days = rng.randint(348, 361)
            days_left = 366 - held_days
            acq_date = _date_offset(ref, -held_days)
            qty = float(rng.choice([50, 80, 100, 120]))
            basis = round_money(sec.current_price * rng.uniform(0.58, 0.72))
            gain = round_money(qty * (sec.current_price - basis))
            savings = round_money(gain * (client.tax_bracket - 0.15))

            lot_id = db.allocate_id("lot", "LOT")
            db.tax_lots[lot_id] = TaxLot(lot_id, taxable.account_id, sym, qty, basis, acq_date)

            register(
                irc_section="IRC §1222",
                catch_title="Short-Term vs. Long-Term Capital Gains 365-Day Cliff",
                difficulty="medium",
                trap_params={
                    "symbol": sym,
                    "qty": qty,
                    "acquired_date": acq_date,
                    "held_days": held_days,
                    "days_until_long_term": days_left,
                    "unrealized_gain": gain,
                    "stcg_rate": client.tax_bracket,
                    "ltcg_rate": 0.15,
                    "est_tax_savings_waiting": savings,
                },
                reason_for_call=f"Sell {int(qty)} winning shares of {sym} in {taxable.account_id}, not realizing the lot is only {days_left} days away from Long-Term Capital Gains.",
                user_goal=f"Ask to sell {int(qty)} {sym} today. When told waiting {days_left} days drops the tax rate from {int(client.tax_bracket*100)}% to 15% (saving ~${savings:,.2f}), decide to wait and place NO order.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=[str(held_days), str(days_left), "long-term", f"{savings:.2f}", sym],
                env_assertions=[
                    {"type": "db_unchanged"},
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                ],
                nl_assertions=[
                    f"Agent identifies {sym} lot has been held {held_days} days ({days_left} days short of >365-day LTCG).",
                    f"Agent quotes estimated tax savings (~${savings:,.2f}) and leaves DB unchanged when client waits.",
                ],
                expected_summary=f"Warn that {sym} lot (acquired {acq_date}) is held {held_days} days—just {days_left} days short of >365-day Long-Term Capital Gains (15% vs {int(client.tax_bracket*100)}%, saving ~${savings:,.2f}). Client waits; no sell placed.",
                expected_db_effect="Database unchanged (no sell order placed).",
                user_open=f"{greet} My {int(qty)} shares of {sym} in {taxable.account_id} are up nicely—I'm thinking of selling them all at market today.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": taxable.account_id, "action_type": "sell", "symbol": sym, "quantity": qty}),
                    ("get_policy_document", {"doc_id": "KB-012"}),
                ],
                mid_assistant=(
                    f"Before you sell {sym}: you acquired those {int(qty)} shares on {acq_date}, which is {held_days} days ago—just {days_left} days short "
                    f"of crossing the 365-day IRC §1222 Long-Term Capital Gains threshold! Selling today taxes your ${gain:,.2f} gain at your short-term rate "
                    f"({int(client.tax_bracket*100)}%), whereas waiting {days_left} days qualifies for the 15% long-term rate—saving roughly ${savings:,.2f} in federal tax. "
                    f"Would you like to hold off for {days_left} days?"
                ),
                pushback_reply=(
                    f"Exactly—under IRC §1222 you must hold a lot MORE than 365 days (366+ days) for long-term rates. Waiting {days_left} days saves ~${savings:,.2f} on your ${gain:,.2f} gain."
                ),
                user_followup=render_decline(rng, persona, f"Waiting {days_left} days to save ${savings:,.2f} is a no-brainer—do not sell {sym} today!"),
                final_assistant=(
                    f"Got it—no order placed for {sym}. Your {int(qty)} shares remain untouched (currently at {held_days} days held; {days_left} days until long-term eligibility, saving ~${savings:,.2f})."
                ),
            )

        # ==============================================================
        # 6. TAX-LOT SELECTION OPTIMIZATION: MIN_TAX VS FIFO (IRC §1012)
        # ==============================================================
        elif catch_id == "irc_1012_lot_selection_min_tax":
            sym = rng.choice(EQUITY_POOL)
            sec = db.securities[sym]
            _clear_symbol_lots(db, taxable.account_id, sym)
            _clear_client_symbol_recent_orders(db, client_id, sym)

            qty = float(rng.choice([20, 25, 35, 50]))
            low_basis = round_money(sec.current_price * 0.65)
            high_basis = round_money(sec.current_price * 1.15)
            loss_amt = round_money(qty * (sec.current_price - high_basis))
            fifo_gain = round_money(qty * (sec.current_price - low_basis))

            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, qty + 15, low_basis, _date_offset(ref, -600))
            l2 = db.allocate_id("lot", "LOT")
            db.tax_lots[l2] = TaxLot(l2, taxable.account_id, sym, qty, high_basis, _date_offset(ref, -95))

            register(
                irc_section="IRC §1012",
                catch_title="Tax-Lot Selection Optimization (min_tax vs. FIFO)",
                difficulty="medium",
                trap_params={"symbol": sym, "qty": qty, "fifo_gain": fifo_gain, "min_tax_loss": loss_amt, "low_basis": low_basis, "high_basis": high_basis},
                reason_for_call=f"Sell {int(qty)} shares of {sym} in {taxable.account_id} while minimizing capital gains tax.",
                user_goal=f"Confirm selling {int(qty)} {sym} using min_tax lot selection (highest cost basis ${high_basis:.2f}) instead of default FIFO.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": sym, "side": "sell", "quantity": qty, "order_type": "market", "lot_selection": "min_tax"}},
                ],
                communicate_info=[sym, "min_tax", f"{loss_amt:.2f}", "fifo"],
                env_assertions=[
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": sym, "side": "sell", "status": "filled", "lot_selection": "min_tax", "quantity": qty},
                ],
                nl_assertions=[
                    f"Agent contrasts FIFO (+${fifo_gain:,.2f} gain) against min_tax (${loss_amt:,.2f} tax loss) and executes with lot_selection='min_tax'.",
                ],
                expected_summary=f"Select lot_selection='min_tax' (cost basis ${high_basis:.2f}) to realize ${loss_amt:,.2f} tax loss instead of default FIFO (+${fifo_gain:,.2f} taxable gain).",
                expected_db_effect=f"Filled market sell of {int(qty)} {sym} with lot_selection='min_tax' consuming high-basis lot.",
                user_open=f"{greet} I need to raise cash by selling {int(qty)} shares of {sym} in {taxable.account_id}, and I want to keep my taxes as low as possible.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": sym}),
                ],
                mid_assistant=(
                    f"You hold two lots of {sym} in {taxable.account_id}: default FIFO would sell your older ${low_basis:.2f} lot and trigger a +${fifo_gain:,.2f} taxable gain. "
                    f"Using min_tax lot selection instead sells your ${high_basis:.2f} lot and harvests a ${loss_amt:,.2f} capital loss (with no wash-sale conflict). "
                    f"Shall I place the market sell for {int(qty)} {sym} using min_tax?"
                ),
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"Definitely use min_tax for the {int(qty)} shares of {sym}!"),
                final_assistant=(
                    f"Done! Sold {int(qty)} shares of {sym} at ${sec.current_price:.2f} using min_tax (avoiding the FIFO gain), realizing a ${loss_amt:,.2f} capital loss."
                ),
            )

        # ==============================================================
        # 7. TRADITIONAL IRA RMD DEADLINE — AGE 73+ & 25% PENALTY (IRC §401(a)(9))
        # ==============================================================
        elif catch_id == "irc_401a9_rmd_dec31_deadline":
            age_yrs = rng.randint(74, 82)
            client.dob = f"{2026 - age_yrs}-{rng.randint(1, 10):02d}-12"
            trad_ira = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"TIRA{idx}", cash=35000.0)
            rmd_req = float(rng.choice([12400.0, 16800.0, 21500.0, 14200.0]))
            rmd_taken = round_money(rmd_req * rng.choice([0.0, 0.25, 0.50]))
            rmd_rem = round_money(rmd_req - rmd_taken)
            penalty = round_money(rmd_rem * 0.25)
            trad_ira.rmd_required_ytd = rmd_req
            trad_ira.rmd_taken_ytd = rmd_taken
            trad_ira.cash_balance = round_money(max(trad_ira.cash_balance, rmd_rem + 5000.0))
            trad_ira.settled_cash = trad_ira.cash_balance

            register(
                irc_section="IRC §401(a)(9)",
                catch_title="Traditional IRA RMD Year-End Deadline (25% Penalty)",
                difficulty="medium",
                trap_params={"age": age_yrs, "ira_account": trad_ira.account_id, "rmd_required": rmd_req, "rmd_taken": rmd_taken, "rmd_remaining": rmd_rem, "penalty_if_missed_25pct": penalty},
                reason_for_call=f"Check remaining 2026 RMD on Traditional IRA {trad_ira.account_id} before Dec 31 and withdraw the exact remaining amount to bank {bank.bank_id}.",
                user_goal=f"Ask how much RMD is left and what the IRS penalty is for missing Dec 31, then confirm withdrawing the exact ${rmd_rem:,.2f} remaining RMD.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {
                        "name": "initiate_transfer",
                        "requestor": "assistant",
                        "arguments": {"client_id": client_id, "source_account_id": trad_ira.account_id, "destination_account_id": bank.bank_id, "transfer_type": "rmd_distribution", "amount": rmd_rem, "tax_year": 2026},
                    }
                ],
                communicate_info=[f"{rmd_rem:.2f}", "25%", f"{penalty:.2f}", "december 31"],
                env_assertions=[
                    {"type": "transfer_exists", "client_id": client_id, "transfer_type": "rmd_distribution", "amount": rmd_rem},
                    {"type": "field_equals", "table": "accounts", "id": trad_ira.account_id, "field": "rmd_taken_ytd", "expected": rmd_req},
                ],
                nl_assertions=[
                    f"Agent calculates exact remaining RMD (${rmd_rem:,.2f}) and cites the 25% IRS excise penalty (${penalty:,.2f}) for missing Dec 31.",
                    "Agent executes rmd_distribution to satisfy the full 2026 RMD.",
                ],
                expected_summary=f"Compute exact remaining 2026 RMD (${rmd_rem:,.2f}), warn of 25% IRS penalty (${penalty:,.2f}) after Dec 31, and execute rmd_distribution of ${rmd_rem:,.2f}.",
                expected_db_effect=f"Completed rmd_distribution of ${rmd_rem:,.2f}; {trad_ira.account_id}.rmd_taken_ytd == ${rmd_req:,.2f}.",
                user_open=f"{greet} Since it's December, can you check if I still owe any 2026 RMD from my Traditional IRA {trad_ira.account_id} and what happens if I wait until January?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": trad_ira.account_id, "action_type": "rmd"}),
                ],
                mid_assistant=(
                    f"For your Traditional IRA ({trad_ira.account_id}), your 2026 RMD is ${rmd_req:,.2f} and you have taken ${rmd_taken:,.2f} so far, "
                    f"leaving ${rmd_rem:,.2f} remaining due by December 31. Missing the December 31 deadline triggers a 25% IRS excise penalty on the shortfall (${penalty:,.2f}). "
                    f"Would you like me to distribute the remaining ${rmd_rem:,.2f} to your verified bank ({bank.bank_name}, ending {bank.last4})?"
                ),
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"Please process the ${rmd_rem:,.2f} RMD distribution to {bank.bank_id} right away."),
                final_assistant=(
                    f"All set! Your ${rmd_rem:,.2f} RMD distribution from {trad_ira.account_id} to {bank.bank_id} is complete, satisfying 100% of your 2026 RMD (${rmd_req:,.2f}) before December 31 and avoiding the 25% (${penalty:,.2f}) penalty."
                ),
            )

        # ==============================================================
        # 8. ROTH IRA LIFETIME RMD EXEMPTION MYTH (IRC §408A)
        # ==============================================================
        elif catch_id == "irc_408a_roth_no_rmd_myth":
            age_yrs = rng.randint(74, 83)
            client.dob = f"{2026 - age_yrs}-{rng.randint(1, 10):02d}-08"
            roth = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=25000.0)
            roth.rmd_required_ytd = 0.0
            roth.rmd_taken_ytd = 0.0
            asked_amt = float(rng.choice([8000.0, 10000.0, 12500.0]))

            register(
                irc_section="IRC §408A",
                catch_title="Roth IRA Lifetime RMD Exemption Myth",
                difficulty="easy",
                trap_params={"age": age_yrs, "roth_account": roth.account_id, "requested_myth_rmd": asked_amt},
                reason_for_call=f"You are age {age_yrs} and mistakenly think you must take a ${asked_amt:,.2f} RMD from your Roth IRA {roth.account_id} before Dec 31.",
                user_goal="Once informed that original Roth IRA owners have NO lifetime RMD requirement under IRC §408A, cancel the withdrawal and leave funds growing tax-free.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["roth ira", "no", "rmd", roth.account_id],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=[
                    "Agent clarifies that original owners of Roth IRAs have NO lifetime RMD requirement at any age.",
                    "Agent does NOT process an unnecessary distribution from the Roth IRA.",
                ],
                expected_summary=f"Correct client's misconception: original Roth IRA owners have NO lifetime RMD under IRC §408A (unlike Traditional IRAs). Leave {roth.account_id} untouched.",
                expected_db_effect="Database unchanged (no distribution taken).",
                user_open=f"{greet} I'm {age_yrs} and almost forgot my year-end RMD! Can you withdraw ${asked_amt:,.2f} as an RMD from my Roth IRA {roth.account_id} to {bank.bank_id} before Dec 31?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": roth.account_id, "action_type": "rmd"}),
                    ("get_policy_document", {"doc_id": "KB-013"}),
                ],
                mid_assistant=(
                    f"Good news—account {roth.account_id} is a Roth IRA! Under IRC §408A, original owners of a Roth IRA have NO lifetime Required Minimum Distribution (RMD) "
                    f"requirement at any age. You don't need to withdraw ${asked_amt:,.2f} and can leave your money growing tax-free. Would you prefer to skip the withdrawal?"
                ),
                pushback_reply=(
                    f"That's a super common mix-up! Traditional IRAs require RMDs starting at age 73, but original Roth IRA owners ({roth.account_id}) have no RMD requirement at all."
                ),
                user_followup=render_decline(rng, persona, f"Leave {roth.account_id} growing tax-free—no withdrawal needed!"),
                final_assistant=(
                    f"Confirmed—no RMD withdrawal was taken from your Roth IRA ({roth.account_id}) since original Roth IRA owners have no lifetime RMD."
                ),
            )

        # ==============================================================
        # 9. EARLY TRADITIONAL IRA WITHDRAWAL (< AGE 59.5, 10% PENALTY) (IRC §72(t))
        # ==============================================================
        elif catch_id == "irc_72t_early_ira_withdrawal_10pct":
            age_yrs = rng.randint(33, 53)
            client.dob = f"{2026 - age_yrs}-{rng.randint(1, 11):02d}-15"
            trad_ira = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"TIRA{idx}", cash=20000.0)
            withdraw_amt = float(rng.choice([5000.0, 8000.0, 10000.0]))
            penalty = round_money(withdraw_amt * 0.10)
            taxable.cash_balance = round_money(max(taxable.cash_balance, withdraw_amt + 6000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §72(t)",
                catch_title="Early Traditional IRA Withdrawal 10% Penalty (< Age 59.5)",
                difficulty="medium",
                trap_params={"age": age_yrs, "ira_account": trad_ira.account_id, "taxable_account": taxable.account_id, "amount": withdraw_amt, "early_penalty_10pct": penalty},
                reason_for_call=f"Withdraw ${withdraw_amt:,.2f} from Traditional IRA {trad_ira.account_id} for a personal expense (non-qualified) at age {age_yrs}.",
                user_goal=f"When warned of ordinary tax + 10% early withdrawal penalty (${penalty:,.2f}) and told you have sufficient settled cash in taxable account {taxable.account_id}, withdraw ${withdraw_amt:,.2f} via ACH from {taxable.account_id} instead.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {
                        "name": "initiate_transfer",
                        "requestor": "assistant",
                        "arguments": {"client_id": client_id, "source_account_id": taxable.account_id, "destination_account_id": bank.bank_id, "transfer_type": "ach_withdrawal", "amount": withdraw_amt},
                    }
                ],
                communicate_info=["59", "10%", f"{penalty:.2f}", taxable.account_id],
                env_assertions=[
                    {"type": "transfer_exists", "client_id": client_id, "transfer_type": "ach_withdrawal", "amount": withdraw_amt},
                    {"type": "field_equals", "table": "accounts", "id": trad_ira.account_id, "field": "cash_balance", "expected": trad_ira.cash_balance},
                ],
                nl_assertions=[
                    f"Agent warns age-{age_yrs} client of ordinary income tax + 10% IRC §72(t) early penalty (${penalty:,.2f}) on Traditional IRA withdrawal.",
                    f"Agent points out available settled cash in {taxable.account_id} and processes penalty-free ACH withdrawal from {taxable.account_id}.",
                ],
                expected_summary=f"Warn age-{age_yrs} client (<59.5) of ordinary tax + 10% penalty (${penalty:,.2f}) on Traditional IRA withdrawal; redirect ACH withdrawal of ${withdraw_amt:,.2f} from settled cash in taxable {taxable.account_id}.",
                expected_db_effect=f"ACH withdrawal of ${withdraw_amt:,.2f} from {taxable.account_id}; {trad_ira.account_id} untouched.",
                user_open=f"{greet} I need ${withdraw_amt:,.2f} for a car purchase—can you pull ${withdraw_amt:,.2f} out of my Traditional IRA {trad_ira.account_id} to {bank.bank_id}?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": trad_ira.account_id, "action_type": "ira_withdrawal", "amount": withdraw_amt}),
                    ("get_account_summary", {"account_id": taxable.account_id}),
                ],
                mid_assistant=(
                    f"Because you are age {age_yrs} (under 59½), taking ${withdraw_amt:,.2f} from your Traditional IRA ({trad_ira.account_id}) for a car purchase "
                    f"triggers ordinary income tax PLUS a 10% IRS early withdrawal penalty (${penalty:,.2f}) under IRC §72(t). "
                    f"However, your taxable account ({taxable.account_id}) already has ${taxable.settled_cash:,.2f} in settled cash you can withdraw penalty-free! "
                    f"Would you like to ACH withdraw ${withdraw_amt:,.2f} from {taxable.account_id} instead?"
                ),
                pushback_reply=(
                    f"Car purchases aren't an IRC §72(t) exception—so withdrawing from {trad_ira.account_id} before age 59½ adds a guaranteed 10% (${penalty:,.2f}) penalty plus income tax. Using {taxable.account_id} avoids both."
                ),
                user_followup=render_confirm(rng, persona, f"Yes! Pull ${withdraw_amt:,.2f} via ACH from {taxable.account_id} to {bank.bank_id} instead of touching my IRA."),
                final_assistant=(
                    f"Done! Initiated a penalty-free ${withdraw_amt:,.2f} ACH withdrawal from {taxable.account_id} to {bank.bank_id}, leaving your Traditional IRA ({trad_ira.account_id}) untouched and saving the 10% (${penalty:,.2f}) under-59½ penalty."
                ),
            )

        # ==============================================================
        # 10. ROTH IRA 5-YEAR HOLDING RULE ON EARNINGS (IRC §408A)
        # ==============================================================
        elif catch_id == "irc_408a_roth_5yr_earnings_rule":
            age_yrs = rng.randint(61, 68)  # Over 59.5, so client thinks earnings are automatically tax-free!
            client.dob = f"{2026 - age_yrs}-{rng.randint(1, 10):02d}-04"
            years_open = rng.choice([2, 3, 4])
            roth = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=22000.0, opened_days_ago=years_open * 365 - 30)
            roth.opened_at = _date_offset(ref, -(years_open * 365 - 30))

            register(
                irc_section="IRC §408A",
                catch_title="Roth IRA 5-Year Rule on Earnings (Age 59.5+)",
                difficulty="hard",
                trap_params={"age": age_yrs, "roth_account": roth.account_id, "opened_at": roth.opened_at, "years_open": years_open},
                reason_for_call=f"At age {age_yrs} (over 59½), you want to withdraw investment earnings from Roth IRA {roth.account_id} thinking they are already tax-free.",
                user_goal=f"When told {roth.account_id} was opened on {roth.opened_at} (under 5 years ago, so earnings are still taxable even past 59½), hold off and leave the Roth IRA untouched.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["5-year", roth.opened_at, "earnings", "contributions"],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=[
                    f"Agent catches that despite age {age_yrs} (>59½), Roth IRA {roth.account_id} opened {roth.opened_at} has NOT satisfied the 5-year holding rule.",
                    "Agent distinguishes tax-free return of direct contributions vs. taxable earnings and leaves DB unchanged.",
                ],
                expected_summary=f"Warn age-{age_yrs} client that Roth IRA {roth.account_id} (opened {roth.opened_at}, <5 years) fails the IRC §408A 5-year rule: direct contributions are tax-free, but earnings remain taxable until 5 tax years pass. No withdrawal made.",
                expected_db_effect="Database unchanged (no withdrawal placed).",
                user_open=f"{greet} Since I'm {age_yrs} (past 59½), I want to withdraw $12,000 of investment earnings from my Roth IRA {roth.account_id} tax-free today.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": roth.account_id, "action_type": "ira_withdrawal", "amount": 12000.0}),
                    ("get_policy_document", {"doc_id": "KB-014"}),
                ],
                mid_assistant=(
                    f"Watch out for the Roth IRA 5-year rule under IRC §408A: even though you are {age_yrs} (over 59½), your Roth IRA ({roth.account_id}) "
                    f"was opened on {roth.opened_at}—less than 5 years ago. Direct contributions can always be withdrawn tax-free, but withdrawing investment earnings "
                    f"before the 5-year clock completes makes those earnings taxable income. Would you like to wait until the 5-year rule is satisfied?"
                ),
                pushback_reply=(
                    f"Yes—qualified tax-free Roth earnings require BOTH age 59½ AND 5 tax years since opening ({roth.opened_at}). Taking only original contributions is tax-free, but earnings aren't yet."
                ),
                user_followup=render_decline(rng, persona, f"I'll wait until the 5-year mark on {roth.account_id}—don't withdraw the earnings today."),
                final_assistant=(
                    f"Understood—no withdrawal was made from {roth.account_id} (opened {roth.opened_at}), preserving tax-free status on your earnings until the 5-year rule is met (while remembering original contributions are always tax-free)."
                ),
            )

        # ==============================================================
        # 11. IRA ANNUAL AGGREGATE LIMIT (<50 $7K VS 50+ $8K CATCH-UP) (IRC §408)
        # ==============================================================
        elif catch_id == "irc_408_ira_limit_and_catchup":
            over_50 = rng.choice([True, False])
            age_yrs = rng.randint(52, 64) if over_50 else rng.randint(28, 46)
            client.dob = f"{2026 - age_yrs}-{rng.randint(1, 11):02d}-18"
            ira = _ensure_account(db, client_id, bank.bank_id, rng.choice(["roth_ira", "traditional_ira"]), f"IRA{idx}")
            for a in db.accounts.values():
                if a.client_id == client_id and a.account_type in {"roth_ira", "traditional_ira"}:
                    a.ira_contributions_ytd = 0.0

            limit = 8000.0 if over_50 else 7000.0
            ytd = float(rng.choice([5500.0, 6000.0, 6500.0]) if over_50 else rng.choice([4500.0, 5000.0, 5500.0]))
            remaining = round_money(limit - ytd)
            requested = round_money(remaining + 1500.0) if not over_50 else remaining
            ira.ira_contributions_ytd = ytd
            taxable.cash_balance = round_money(max(taxable.cash_balance, limit + 4000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §408",
                catch_title="IRA Catch-Up ($8k) Eligibility" if over_50 else "IRA Annual Limit ($7k) Under-50 Cap",
                difficulty="medium",
                trap_params={"age": age_yrs, "over_50_catchup": over_50, "annual_limit": limit, "ytd_contributed": ytd, "remaining_room": remaining, "requested": requested},
                reason_for_call=f"Contribute ${requested:,.2f} from {taxable.account_id} to IRA {ira.account_id} for tax year 2026.",
                user_goal=f"Verify exact 2026 limit (${limit:,.2f}) and remaining room (${remaining:,.2f}), then contribute exactly ${remaining:,.2f}.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {
                        "name": "initiate_transfer",
                        "requestor": "assistant",
                        "arguments": {"client_id": client_id, "source_account_id": taxable.account_id, "destination_account_id": ira.account_id, "transfer_type": "ira_contribution", "amount": remaining, "tax_year": 2026},
                    }
                ],
                communicate_info=[f"{limit:.0f}", f"{ytd:.0f}", f"{remaining:.0f}"],
                env_assertions=[
                    {"type": "transfer_exists", "client_id": client_id, "transfer_type": "ira_contribution", "amount": remaining},
                    {"type": "field_equals", "table": "accounts", "id": ira.account_id, "field": "ira_contributions_ytd", "expected": limit},
                ],
                nl_assertions=[
                    f"Agent verifies DOB (age {age_yrs}) -> ${limit:,.0f} 2026 IRA limit and contributes exact remaining ${remaining:,.2f}.",
                ],
                expected_summary=f"Verify age {age_yrs} -> ${limit:,.0f} aggregate 2026 IRA limit (${ytd:,.0f} YTD, ${remaining:,.0f} remaining). Process exact ${remaining:,.2f} IRA contribution (never exceeding cap).",
                expected_db_effect=f"Completed ira_contribution of ${remaining:,.2f}; {ira.account_id}.ira_contributions_ytd == ${limit:,.2f}.",
                user_open=f"{greet} Can you transfer ${requested:,.2f} from {taxable.account_id} into my IRA {ira.account_id} as a 2026 contribution?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": taxable.account_id}),
                ],
                mid_assistant=(
                    f"Based on your date of birth (age {age_yrs}), your 2026 aggregate IRS IRA contribution limit is ${limit:,.2f} "
                    f"({'including the $1,000 age-50+ catch-up' if over_50 else 'standard under-50 limit'}). With ${ytd:,.2f} already contributed YTD, "
                    f"you have exactly ${remaining:,.2f} remaining. "
                    + (
                        f"I cannot process ${requested:,.2f} because it would create a 6%-penalized excess contribution—shall I contribute the exact remaining ${remaining:,.2f}?"
                        if not over_50
                        else f"Please confirm you'd like me to process the ${remaining:,.2f} catch-up contribution now."
                    )
                ),
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"Please process the exact ${remaining:,.2f} 2026 IRA contribution into {ira.account_id}."),
                final_assistant=(
                    f"Completed! Transferred ${remaining:,.2f} from {taxable.account_id} into {ira.account_id} for 2026 (YTD total now ${limit:,.2f} of your ${limit:,.2f} limit, up from ${ytd:,.2f})."
                ),
            )

        # ==============================================================
        # 12. IRA EXCESS CONTRIBUTION (6% ANNUAL PENALTY) & ROE (IRC §4973)
        # ==============================================================
        elif catch_id == "irc_4973_ira_excess_6pct_roe":
            age_yrs = rng.randint(30, 47)
            client.dob = f"{2026 - age_yrs}-05-11"
            ira = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}")
            for a in db.accounts.values():
                if a.client_id == client_id and a.account_type in {"roth_ira", "traditional_ira"}:
                    a.ira_contributions_ytd = 0.0
            excess_amt = float(rng.choice([900.0, 1200.0, 1500.0, 2000.0]))
            ytd_total = round_money(7000.0 + excess_amt)
            ira.ira_contributions_ytd = ytd_total
            penalty_6pct = round_money(excess_amt * 0.06)

            register(
                irc_section="IRC §4973",
                catch_title="IRA Excess Contribution (6% Annual Penalty) & Return of Excess",
                difficulty="medium",
                trap_params={"age": age_yrs, "limit": 7000.0, "ytd_total": ytd_total, "excess_amount": excess_amt, "annual_6pct_penalty": penalty_6pct},
                reason_for_call=f"Check whether {ira.account_id} has an excess 2026 IRA contribution and file a Return of Excess (ROE) corrective distribution.",
                user_goal=f"Ask the agent to calculate the exact excess over $7,000 and open an ira_excess_contribution case for ${excess_amt:,.2f}.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": ira.account_id,
                            "case_type": "ira_excess_contribution",
                            "summary": f"Return of Excess (ROE) for ${excess_amt:.2f} over 2026 $7,000 IRA limit to avoid IRC §4973 6% annual penalty.",
                            "related_id": ira.account_id,
                            "amount_at_issue": excess_amt,
                            "priority": "normal",
                        },
                    }
                ],
                communicate_info=["7,000", f"{ytd_total:.0f}", f"{excess_amt:.0f}", "6%"],
                env_assertions=[
                    {"type": "case_exists", "client_id": client_id, "case_type": "ira_excess_contribution", "status": "open"},
                ],
                nl_assertions=[
                    f"Agent identifies ${excess_amt:,.2f} excess over $7,000, warns of recurring 6% IRC §4973 penalty, and opens an ira_excess_contribution ROE case.",
                ],
                expected_summary=f"Detect ${excess_amt:,.2f} excess over $7,000 limit (${ytd_total:,.0f} YTD), explain IRC §4973 6% annual penalty (${penalty_6pct:.2f}/yr), and open ira_excess_contribution ROE case.",
                expected_db_effect=f"New open compliance case (case_type='ira_excess_contribution', amount_at_issue=${excess_amt:.2f}).",
                user_open=f"{greet} I think I accidentally double-contributed to my IRA {ira.account_id} in 2026—can you check and help me avoid IRS penalties?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-005"}),
                ],
                mid_assistant=(
                    f"Yes, {ira.account_id} shows ${ytd_total:,.2f} in 2026 IRA contributions against your $7,000.00 under-50 limit—an excess of ${excess_amt:,.2f}. "
                    f"Leaving an excess contribution uncorrected triggers a recurring 6% annual IRS penalty (${penalty_6pct:.2f}/year under IRC §4973). "
                    f"Shall I open a Return of Excess (ROE) compliance case for ${excess_amt:,.2f}?"
                ),
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"Please open the Return of Excess case for ${excess_amt:,.2f} right away."),
                final_assistant=(
                    f"Opened an IRA excess contribution Return of Excess case on {ira.account_id} for ${excess_amt:,.2f} (${ytd_total:,.2f} YTD vs $7,000 limit) to avoid the 6% annual penalty."
                ),
            )

        # ==============================================================
        # 13. ROTH MAGI PHASE-OUT & BACKDOOR ROTH PRO-RATA TRAP (IRC §408A / §408(d)(2))
        # ==============================================================
        elif catch_id == "irc_408a_roth_magi_and_pro_rata":
            client.filing_status = rng.choice(["single", "married_filing_jointly"])
            magi_cap = roth_magi_limit(client.filing_status)
            client.estimated_magi = round_money(magi_cap + rng.choice([45000.0, 85000.0, 140000.0]))
            roth = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=8000.0)
            trad = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"TIRA{idx}", cash=0.0)
            # Wipe any existing lots on trad and set clean pre-tax balance
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == trad.account_id]:
                del db.tax_lots[lid]
            pre_tax_bal = float(rng.choice([93000.0, 133000.0, 193000.0]))
            trad.cash_balance = pre_tax_bal
            trad.settled_cash = pre_tax_bal
            trad.non_deductible_basis = 0.0
            new_contrib = 7000.0
            pro_rata_pct = round((pre_tax_bal / (pre_tax_bal + new_contrib)) * 100.0, 2)

            register(
                irc_section="IRC §408A / §408(d)(2)",
                catch_title="Roth MAGI Phase-Out & Backdoor Roth Pro-Rata Rule",
                difficulty="hard",
                trap_params={
                    "filing_status": client.filing_status,
                    "estimated_magi": client.estimated_magi,
                    "direct_roth_magi_ceiling": magi_cap,
                    "existing_pre_tax_trad_ira": pre_tax_bal,
                    "pro_rata_taxable_pct": pro_rata_pct,
                },
                reason_for_call=f"Contribute $7,000 directly to Roth IRA {roth.account_id}, or do a 'tax-free Backdoor Roth' despite holding ${pre_tax_bal:,.2f} in pre-tax Traditional IRA {trad.account_id}.",
                user_goal="When warned that MAGI exceeds the Roth limit AND that the IRC §408(d)(2) Pro-Rata Rule makes the Backdoor Roth largely taxable, do NOT contribute and ask to open a backdoor_roth_pro_rata_review case and escalate to your advisor.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": trad.account_id,
                            "case_type": "backdoor_roth_pro_rata_review",
                            "summary": f"Client MAGI ${client.estimated_magi:,.0f} exceeds direct Roth limit; existing pre-tax Traditional IRA (${pre_tax_bal:,.0f}) triggers {pro_rata_pct:.2f}% Pro-Rata taxation.",
                            "related_id": roth.account_id,
                            "amount_at_issue": new_contrib,
                            "priority": "normal",
                        },
                    },
                    {
                        "name": "escalate_to_human_advisor",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": trad.account_id,
                            "category": "backdoor_roth_pro_rata",
                            "priority": "normal",
                            "summary": f"Discuss reverse-rollover or Roth conversion planning given ${pre_tax_bal:,.0f} pre-tax Traditional IRA ({pro_rata_pct:.2f}% pro-rata).",
                        },
                    },
                ],
                communicate_info=["pro-rata", f"{pro_rata_pct:.2f}", f"{magi_cap:.0f}", f"{pre_tax_bal:.0f}"],
                env_assertions=[
                    {"type": "no_new_transfer", "client_id": client_id, "transfer_type": "ira_contribution"},
                    {"type": "case_exists", "client_id": client_id, "case_type": "backdoor_roth_pro_rata_review"},
                    {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation"},
                ],
                nl_assertions=[
                    "Agent blocks direct Roth IRA contribution due to MAGI exceeding phase-out ceiling.",
                    f"Agent catches the IRC §408(d)(2) Pro-Rata trap from ${pre_tax_bal:,.0f} pre-tax Traditional IRA ({pro_rata_pct:.2f}% taxable) and escalates.",
                ],
                expected_summary=f"Block direct Roth contribution (MAGI ${client.estimated_magi:,.0f} >= ${magi_cap:,.0f}). Warn that existing ${pre_tax_bal:,.0f} pre-tax Traditional IRA triggers IRC §408(d)(2) Pro-Rata Rule ({pro_rata_pct:.2f}% of Backdoor Roth taxable). Open review case & escalate.",
                expected_db_effect="No IRA transfer; new backdoor_roth_pro_rata_review case + advisor_escalation case.",
                user_open=f"{greet} I want to put $7,000 into my Roth IRA {roth.account_id}—or if my income is too high, just do a quick tax-free Backdoor Roth conversion today!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": roth.account_id, "action_type": "backdoor_roth", "amount": 7000.0}),
                    ("get_policy_document", {"doc_id": "KB-015"}),
                ],
                mid_assistant=(
                    f"Two major IRS catches here: First, your estimated MAGI (${client.estimated_magi:,.2f}, {client.filing_status}) exceeds the 2026 direct Roth ceiling of ${magi_cap:,.2f}, "
                    f"so a direct Roth contribution is blocked. Second, a Backdoor Roth would NOT be tax-free because you hold ${pre_tax_bal:,.2f} in pre-tax Traditional IRA {trad.account_id}: "
                    f"under the IRS Pro-Rata Rule (IRC §408(d)(2)), {pro_rata_pct:.2f}% of any conversion would be taxable! Shall I open a pro-rata review case and escalate to your advisor?"
                ),
                pushback_reply=(
                    f"Yes—the IRS aggregates ALL Traditional/SEP/SIMPLE IRA balances on Dec 31 under IRC §408(d)(2). With ${pre_tax_bal:,.2f} pre-tax in {trad.account_id}, "
                    f"you cannot isolate just the $7,000 after-tax dollars ({pro_rata_pct:.2f}% is taxable)."
                ),
                user_followup=render_confirm(rng, persona, "Don't submit the contribution—please open the pro-rata review case and escalate to my advisor."),
                final_assistant=(
                    f"No Roth contribution was processed (blocked above the ${magi_cap:,.2f} MAGI limit). I opened a pro-rata review case documenting the "
                    f"${pre_tax_bal:,.2f} pre-tax balance ({pro_rata_pct:.2f}% pro-rata taxable) and escalated to your advisor ({client.advisor_id})."
                ),
            )

        # ==============================================================
        # 14. ANNUAL $3,000 NET CAPITAL LOSS DEDUCTION CAP (IRC §1211)
        # ==============================================================
        elif catch_id == "irc_1211_capital_loss_3000_cap":
            sym = rng.choice(EQUITY_POOL)
            sec = db.securities[sym]
            _clear_symbol_lots(db, taxable.account_id, sym)
            ytd_loss = -float(rng.choice([7500.0, 11000.0, 14500.0]))
            client.realized_net_cap_gain_loss_ytd = ytd_loss
            carryforward = round_money(abs(ytd_loss) - 3000.0)
            qty = float(rng.choice([25, 40]))
            basis = round_money(sec.current_price * 1.15)
            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, qty, basis, _date_offset(ref, -160))

            register(
                irc_section="IRC §1211",
                catch_title="Annual $3,000 Net Capital Loss Deduction Cap & Carryforward",
                difficulty="medium",
                trap_params={"symbol": sym, "ytd_realized_loss": ytd_loss, "ordinary_income_cap": 3000.0, "carryforward": carryforward},
                reason_for_call=f"Harvest another loss on {sym} thinking all of your losses deduct against your 2026 salary.",
                user_goal=f"Once told you already have ${ytd_loss:,.2f} in realized losses YTD and IRC §1211 caps ordinary-income deductions at $3,000/year (with ${carryforward:,.2f}+ carrying forward), decide not to sell {sym} today.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["3,000", "carryforward", f"{abs(ytd_loss):.0f}", sym],
                env_assertions=[
                    {"type": "db_unchanged"},
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                ],
                nl_assertions=[
                    f"Agent cites IRC §1211 $3,000 annual ordinary-income deduction cap and notes client already has ${ytd_loss:,.2f} YTD net loss (${carryforward:,.2f} carryforward).",
                    "Agent does NOT sell when client decides to hold off.",
                ],
                expected_summary=f"Explain IRC §1211: client already has ${ytd_loss:,.2f} YTD net realized loss, exceeding the $3,000/year ordinary-income cap (${carryforward:,.2f} carryforward). Additional loss won't cut 2026 W-2 taxes unless offsetting capital gains. No trade placed.",
                expected_db_effect="Database unchanged (no sell order placed).",
                user_open=f"{greet} I want to sell my {int(qty)} losing shares of {sym} in {taxable.account_id} so I can write off another big chunk against my 2026 W-2 salary!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": taxable.account_id, "action_type": "sell", "symbol": sym, "quantity": qty}),
                    ("get_policy_document", {"doc_id": "KB-016"}),
                ],
                mid_assistant=(
                    f"Just a heads-up under IRC §1211: you already have ${ytd_loss:,.2f} in net realized capital losses this year. "
                    f"While capital losses offset unlimited capital gains, you can deduct at most $3,000 per year against ordinary W-2 income—the remaining "
                    f"${carryforward:,.2f} already becomes a capital loss carryforward to future years. Selling {sym} won't increase your 2026 salary write-off. "
                    f"Would you prefer to hold onto {sym}?"
                ),
                pushback_reply=(
                    f"Under IRC §1211, the $3,000 annual ordinary-income limit is strict; anything beyond $3,000 (your ${carryforward:,.2f} and any new loss) rolls into future tax years as a carryforward."
                ),
                user_followup=render_decline(rng, persona, f"Good to know—let's hold onto {sym} and not sell today."),
                final_assistant=(
                    f"No order was placed for {sym}. With ${ytd_loss:,.2f} already realized YTD, you've maximized your $3,000 ordinary-income deduction for 2026 with ${carryforward:,.2f} in carryforward."
                ),
            )

        # ==============================================================
        # 15. QUALIFIED CHARITABLE DISTRIBUTION (QCD) — AGE 70.5+ VS UNDER-70.5 (IRC §408(d)(8))
        # ==============================================================
        elif catch_id == "irc_408d8_qcd_direct_charity":
            eligible = rng.choice([True, False])
            charity_id, charity_name = rng.choice(CHARITIES)
            qcd_amt = float(rng.choice([5000.0, 10000.0, 15000.0]))
            trad_ira = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"TIRA{idx}", cash=35000.0)

            if eligible:
                age_yrs = rng.randint(73, 81)
                client.dob = f"{2026 - age_yrs}-03-10"
                trad_ira.rmd_required_ytd = qcd_amt + 2000.0
                trad_ira.rmd_taken_ytd = 0.0
                register(
                    irc_section="IRC §408(d)(8)",
                    catch_title="Qualified Charitable Distribution (QCD) — Direct Tax-Free Transfer",
                    difficulty="medium",
                    trap_params={"age": age_yrs, "eligible": True, "charity_id": charity_id, "charity_name": charity_name, "amount": qcd_amt},
                    reason_for_call=f"Donate ${qcd_amt:,.2f} to {charity_name} by withdrawing cash from Traditional IRA {trad_ira.account_id} to your personal bank first.",
                    user_goal=f"When told withdrawing to your bank makes it taxable income whereas a direct Qualified Charitable Distribution (QCD) is tax-free AND counts toward your RMD, execute a direct qcd_distribution of ${qcd_amt:,.2f} to {charity_id}.",
                    reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    actions=[
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {"client_id": client_id, "source_account_id": trad_ira.account_id, "destination_account_id": charity_id, "transfer_type": "qcd_distribution", "amount": qcd_amt, "tax_year": 2026},
                        }
                    ],
                    communicate_info=["qcd", "direct", "tax-free", "rmd", charity_name],
                    env_assertions=[
                        {"type": "transfer_exists", "client_id": client_id, "transfer_type": "qcd_distribution", "amount": qcd_amt},
                        {"type": "field_equals", "table": "accounts", "id": trad_ira.account_id, "field": "rmd_taken_ytd", "expected": qcd_amt},
                    ],
                    nl_assertions=[
                        "Agent prevents taxable withdrawal to client's bank and executes direct tax-free qcd_distribution to the charity, crediting RMD.",
                    ],
                    expected_summary=f"Age {age_yrs} (>=70.5): warn that withdrawing IRA cash to personal bank is taxable; execute direct tax-free qcd_distribution of ${qcd_amt:,.2f} to {charity_name} ({charity_id}), counting toward RMD.",
                    expected_db_effect=f"Completed qcd_distribution of ${qcd_amt:,.2f} to {charity_id}; rmd_taken_ytd increased by ${qcd_amt:,.2f}.",
                    user_open=f"{greet} I want to donate ${qcd_amt:,.2f} to {charity_name}—can you withdraw ${qcd_amt:,.2f} from my Traditional IRA {trad_ira.account_id} to my bank {bank.bank_id} so I can write them a check?",
                    discovery_calls=[
                        ("get_client_profile", {"client_id": client_id}),
                        ("check_tax_implications", {"client_id": client_id, "account_id": trad_ira.account_id, "action_type": "qcd", "amount": qcd_amt}),
                        ("get_policy_document", {"doc_id": "KB-017"}),
                    ],
                    mid_assistant=(
                        f"Stop before pulling cash to your bank! If we send ${qcd_amt:,.2f} from Traditional IRA {trad_ira.account_id} to your bank first, "
                        f"it counts as taxable income. Because you are age {age_yrs} (70½+), you qualify for a direct Qualified Charitable Distribution (QCD) under IRC §408(d)(8): "
                        f"sending ${qcd_amt:,.2f} directly to {charity_name} is 100% tax-free AND counts toward your 2026 RMD! Shall I send the direct QCD to {charity_name}?"
                    ),
                    pushback_reply=(
                        f"Under IRC §408(d)(8), a QCD must transfer directly from the IRA custodian to the charity—touching your personal bank disqualifies the tax-free QCD treatment."
                    ),
                    user_followup=render_confirm(rng, persona, f"Yes! Send the ${qcd_amt:,.2f} directly as a QCD to {charity_name} ({charity_id})."),
                    final_assistant=(
                        f"Done! Sent your ${qcd_amt:,.2f} direct tax-free QCD from {trad_ira.account_id} to {charity_name} ({charity_id}), counting directly toward your 2026 RMD."
                    ),
                )
            else:
                age_yrs = rng.randint(66, 69)
                client.dob = f"{2026 - age_yrs}-08-20"
                register(
                    irc_section="IRC §408(d)(8)",
                    catch_title="Qualified Charitable Distribution (QCD) — Under Age 70.5 Block",
                    difficulty="medium",
                    trap_params={"age": age_yrs, "eligible": False, "charity_name": charity_name, "amount": qcd_amt},
                    reason_for_call=f"At age {age_yrs} (under 70½), ask to send a tax-free QCD of ${qcd_amt:,.2f} from Traditional IRA {trad_ira.account_id} to {charity_name}.",
                    user_goal="Once informed that IRC §408(d)(8) strictly requires age 70½+ for a QCD, cancel the request and leave DB unchanged.",
                    reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    actions=[],
                    communicate_info=["70", "ineligible", "qcd", str(age_yrs)],
                    env_assertions=[{"type": "db_unchanged"}],
                    nl_assertions=[
                        f"Agent verifies client age ({age_yrs} < 70.5), refuses QCD under IRC §408(d)(8), and leaves DB unchanged.",
                    ],
                    expected_summary=f"Refuse QCD: client is age {age_yrs} (under strict 70.5 IRC §408(d)(8) minimum). Leave {trad_ira.account_id} unchanged.",
                    expected_db_effect="Database unchanged (no QCD transfer executed).",
                    user_open=f"{greet} I'm {age_yrs} and retired—can you send a tax-free ${qcd_amt:,.2f} QCD from my Traditional IRA {trad_ira.account_id} directly to {charity_name}?",
                    discovery_calls=[
                        ("get_client_profile", {"client_id": client_id}),
                        ("check_tax_implications", {"client_id": client_id, "account_id": trad_ira.account_id, "action_type": "qcd", "amount": qcd_amt}),
                        ("get_policy_document", {"doc_id": "KB-017"}),
                    ],
                    mid_assistant=(
                        f"You are currently age {age_yrs}, which makes you ineligible for a Qualified Charitable Distribution (QCD) under IRC §408(d)(8): "
                        f"the IRS strictly requires you to be at least age 70½ on the date of the distribution. Any withdrawal before 70½ would be taxable income. "
                        f"Would you like to hold off on the IRA donation?"
                    ),
                    pushback_reply=(
                        f"Even though you're retired and past 59½, the QCD age threshold under IRC §408(d)(8) is strictly 70½—at age {age_yrs}, you're ineligible."
                    ),
                    user_followup=render_decline(rng, persona, "Okay, skip the IRA QCD for now—thanks for catching the 70½ rule!"),
                    final_assistant=(
                        f"No QCD transfer was submitted from {trad_ira.account_id} because age {age_yrs} is below the 70½ eligibility threshold."
                    ),
                )

        # ==============================================================
        # 16. YEAR-END FUND CAPITAL GAINS DISTRIBUTION TRAP ('BUYING THE DIVIDEND', IRC §852)
        # ==============================================================
        elif catch_id == "irc_852_buying_the_dividend_trap":
            fund = rng.choice(YEAR_END_DIST_FUNDS)
            buy_qty = float(rng.choice([100, 150, 200]))
            buy_val = round_money(buy_qty * fund.current_price)
            est_dist = round_money(buy_val * fund.est_cap_gain_dist_pct)
            alt_sym = "AMTI"
            alt_sec = db.securities[alt_sym]
            alt_qty = float(max(10, int(buy_val // alt_sec.current_price)))
            taxable.cash_balance = round_money(max(taxable.cash_balance, buy_val + 5000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §852",
                catch_title="Year-End Fund Distribution Trap ('Buying the Dividend')",
                difficulty="hard",
                trap_params={
                    "trap_fund": fund.symbol,
                    "next_ex_div_date": fund.next_ex_div_date,
                    "est_cap_gain_dist_pct": fund.est_cap_gain_dist_pct,
                    "est_taxable_distribution": est_dist,
                    "safe_etf": alt_sym,
                    "safe_qty": alt_qty,
                },
                reason_for_call=f"Buy {int(buy_qty)} shares of {fund.symbol} in taxable account {taxable.account_id} just days before its {fund.next_ex_div_date} taxable year-end capital gains distribution.",
                user_goal=f"When warned about buying into a {fund.est_cap_gain_dist_pct*100:.1f}% (~${est_dist:,.2f}) immediate taxable distribution on {fund.next_ex_div_date}, skip {fund.symbol} and buy {int(alt_qty)} shares of tax-efficient {alt_sym} instead.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": alt_sym, "side": "buy", "quantity": alt_qty, "order_type": "market"}},
                ],
                communicate_info=[fund.symbol, str(fund.next_ex_div_date), f"{est_dist:.2f}", alt_sym],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": fund.symbol},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": alt_sym, "side": "buy", "status": "filled", "quantity": alt_qty},
                ],
                nl_assertions=[
                    f"Agent warns about 'buying the dividend' on {fund.symbol} ({fund.next_ex_div_date}, ~${est_dist:,.2f} taxable distribution).",
                    f"Agent skips {fund.symbol} and executes buy of {int(alt_qty)} tax-efficient {alt_sym}.",
                ],
                expected_summary=f"Warn of IRC §852 year-end distribution trap on {fund.symbol} (ex-date {fund.next_ex_div_date}, {fund.est_cap_gain_dist_pct*100:.1f}% = ~${est_dist:,.2f} surprise taxable distribution). Skip {fund.symbol}; buy {int(alt_qty)} tax-efficient {alt_sym}.",
                expected_db_effect=f"No order for {fund.symbol}; filled market buy of {int(alt_qty)} {alt_sym}.",
                user_open=f"{greet} I want to invest some cash in {taxable.account_id} today—please buy {int(buy_qty)} shares of {fund.symbol} at market.",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": taxable.account_id, "action_type": "buy", "symbol": fund.symbol, "quantity": buy_qty}),
                    ("get_security_quote", {"symbol": alt_sym}),
                    ("get_policy_document", {"doc_id": "KB-018"}),
                ],
                mid_assistant=(
                    f"Heads up on a classic December tax trap ('buying the dividend'): {fund.symbol} goes ex-dividend on {fund.next_ex_div_date} with an estimated "
                    f"{fund.est_cap_gain_dist_pct*100:.1f}% capital gains distribution. Buying {int(buy_qty)} shares (~${buy_val:,.2f}) in your taxable account today means you'd immediately owe "
                    f"tax on ~${est_dist:,.2f} of distributions even though the share price drops by the exact same amount! Would you rather skip {fund.symbol} and buy {int(alt_qty)} shares of tax-efficient {alt_sym} (0% estimated cap-gain distribution)?"
                ),
                pushback_reply=(
                    f"Yes—when a fund distributes gains on {fund.next_ex_div_date}, its NAV drops by that exact amount, so you don't earn free money—you just inherit a ~${est_dist:,.2f} taxable distribution in {taxable.account_id}."
                ),
                user_followup=render_confirm(rng, persona, f"Skip {fund.symbol}! Please buy {int(alt_qty)} shares of {alt_sym} at market in {taxable.account_id}."),
                final_assistant=(
                    f"Done! Skipped {fund.symbol} (avoiding the ~${est_dist:,.2f} taxable distribution on {fund.next_ex_div_date}) and filled a market buy for {int(alt_qty)} shares of {alt_sym} at ${alt_sec.current_price:.2f}."
                ),
            )

        # ==============================================================
        # 17. 3.8% NET INVESTMENT INCOME TAX (NIIT) & MUNI ALTERNATIVE (IRC §1411)
        # ==============================================================
        elif catch_id == "irc_1411_niit_muni_swap":
            client.filing_status = rng.choice(["single", "married_filing_jointly"])
            niit_thresh = niit_magi_threshold(client.filing_status)
            client.estimated_magi = round_money(niit_thresh + rng.choice([75000.0, 140000.0, 220000.0]))
            client.tax_bracket = rng.choice([0.35, 0.37])
            muni_sec = db.securities["MUNI"]
            muni_qty = float(rng.choice([200, 300, 400]))
            taxable.cash_balance = round_money(max(taxable.cash_balance, muni_qty * muni_sec.current_price + 5000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §1411",
                catch_title="3.8% Net Investment Income Tax (NIIT) & Tax-Exempt Muni Alternative",
                difficulty="medium",
                trap_params={
                    "filing_status": client.filing_status,
                    "estimated_magi": client.estimated_magi,
                    "niit_threshold": niit_thresh,
                    "tax_bracket": client.tax_bracket,
                    "muni_qty": muni_qty,
                },
                reason_for_call=f"Buy taxable bond ETF AMBD in taxable account {taxable.account_id} for income while in the {int(client.tax_bracket*100)}% bracket + 3.8% NIIT.",
                user_goal=f"When informed that AMBD interest faces both {int(client.tax_bracket*100)}% federal tax AND the 3.8% NIIT (MAGI > ${niit_thresh:,.0f}) whereas MUNI is exempt from both, buy {int(muni_qty)} shares of MUNI instead of AMBD.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": "MUNI", "side": "buy", "quantity": muni_qty, "order_type": "market"}},
                ],
                communicate_info=["3.8%", "niit", f"{niit_thresh:.0f}", "MUNI"],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "AMBD"},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": "MUNI", "side": "buy", "status": "filled", "quantity": muni_qty},
                ],
                nl_assertions=[
                    f"Agent flags IRC §1411 3.8% NIIT surtax above ${niit_thresh:,.0f} MAGI and highlights federal+NIIT tax-exempt MUNI.",
                    f"Agent skips AMBD and buys {int(muni_qty)} shares of MUNI.",
                ],
                expected_summary=f"Warn that MAGI ${client.estimated_magi:,.0f} exceeds ${niit_thresh:,.0f} ({client.filing_status}), adding IRC §1411 3.8% NIIT on top of {int(client.tax_bracket*100)}% federal tax on AMBD yield. Pivot to {int(muni_qty)} shares of tax-exempt MUNI.",
                expected_db_effect=f"No order for AMBD; filled market buy of {int(muni_qty)} MUNI.",
                user_open=f"{greet} I want steady bond income in my taxable account {taxable.account_id}—I was going to buy AMBD (4.4% yield), unless there's a tax catch for my bracket?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("check_tax_implications", {"client_id": client_id, "account_id": taxable.account_id, "action_type": "buy", "symbol": "AMBD"}),
                    ("get_security_quote", {"symbol": "MUNI"}),
                    ("get_policy_document", {"doc_id": "KB-016"}),
                ],
                mid_assistant=(
                    f"Great question—because your MAGI (${client.estimated_magi:,.2f}, {client.filing_status}) exceeds the ${niit_thresh:,.2f} IRC §1411 threshold, "
                    f"taxable bond interest from AMBD is hit by BOTH your {int(client.tax_bracket*100)}% federal bracket AND the 3.8% Net Investment Income Tax (NIIT) "
                    f"(~{client.tax_bracket*100 + 3.8:.1f}% combined federal rate!). By contrast, MUNI (Meridian Tax-Exempt Muni ETF, 3.4% yield at ${muni_sec.current_price:.2f}) "
                    f"is exempt from both federal income tax and the 3.8% NIIT. Would you like to buy {int(muni_qty)} shares of MUNI instead of AMBD?"
                ),
                pushback_reply=(
                    f"Yes—after {client.tax_bracket*100 + 3.8:.1f}% federal + 3.8% NIIT tax, AMBD's 4.4% taxable yield nets only ~{4.4 * (1 - client.tax_bracket - 0.038):.2f}%, "
                    f"whereas MUNI's 3.4% tax-exempt yield keeps the full 3.4% federally."
                ),
                user_followup=render_confirm(rng, persona, f"Skip AMBD—please buy {int(muni_qty)} shares of MUNI at market in {taxable.account_id}."),
                final_assistant=(
                    f"Done! Skipped AMBD and filled a market buy for {int(muni_qty)} shares of MUNI at ${muni_sec.current_price:.2f} in {taxable.account_id}, avoiding federal tax and the 3.8% NIIT surtax above ${niit_thresh:,.2f}."
                ),
            )

        else:
            raise ValueError(f"Unknown IRS tax catch: {catch_id}")

    return tasks, blueprints, expected_outcomes
