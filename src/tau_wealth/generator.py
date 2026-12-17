"""Reproducible synthetic Wealth Management & Brokerage dataset generator.

Produces:
- db.json (initial relational brokerage state)
- policy.md & knowledge_base/*.md + index.json
- tasks.json & split_tasks.json (tau2-bench compatible)
- conversations.jsonl (live-executed, auto-verified multi-turn gold trajectories)
- tabular/*.csv (and optional *.parquet if pyarrow is installed)
- dataset_manifest.json (summary stats & verification report)
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import csv
import json
import os
import random
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .enrichment import (
    build_audit_documentation_turn,
    build_historical_followup_turn,
    build_workaround_pivot_turn,
    classify_risk_and_attack,
    compute_client_portfolio_snapshot,
    current_macro_snapshot,
    enrich_db_tabular_rows,
    extract_turn_and_flat_rows,
    generate_macro_history,
    populate_client_historical_context,
)
from .environment import WealthEnvironment
from .evaluator import TaskEvaluator
from .models import (
    Account,
    Client,
    ComplianceCase,
    LinkedBank,
    Order,
    Security,
    TaxLot,
    Transfer,
    WealthDB,
    round_money,
    round_shares,
)
from .last_exam_scenarios import LAST_EXAM_CATALOG, build_last_exam_scenarios
from .policies import KNOWLEDGE_BASE_DOCS, MASTER_POLICY_MD
from .rubric_scorer import build_weighted_rubric
from .tax_scenarios import IRS_TAX_CATCH_CATALOG, build_tax_catch_scenarios
from .tools import add_business_days, compute_account_metrics, ira_annual_limit_for_client

FIRST_NAMES = [
    "Elena", "Marcus", "Priya", "Daniel", "Hannah", "David", "Sofia", "Julian",
    "Maya", "Nathan", "Claire", "Omar", "Rachel", "Victor", "Naomi", "Lucas",
    "Ananya", "Trevor", "Camila", "Ethan", "Nadia", "Arthur", "Grace", "Samuel",
    "Tessa", "Kieran", "Mina", "Gabriel", "Lauren", "Devon", "Isabelle", "Owen",
    "Farah", "Caleb", "Audrey", "Rohan", "Evelyn", "Miles", "Aaliyah", "Grant",
]

LAST_NAMES = [
    "Vance", "Patel", "Chen", "Morales", "Kowalski", "Okafor", "Lindqvist", "Bhatia",
    "Sorensen", "Delgado", "Takahashi", "Haddad", "Whitaker", "Rosario", "Mercer",
    "Alvarez", "Gallagher", "Subramanian", "Holloway", "Carver", "Pellegrini",
    "Keller", "Nguyen", "Sinclair", "Mendoza", "Abrams", "Choudhury", "Sterling",
    "Vargas", "Donovan", "Kimura", "Callahan", "Castillo", "Reddy", "Prescott",
]

STATES = ["CA", "NY", "TX", "WA", "MA", "IL", "FL", "CO", "NJ", "VA", "NC", "GA"]
BANK_NAMES = [
    "First Republic National",
    "Pacific Crest Bank",
    "Atlantic Commerce Bank",
    "Summit Trust Checking",
    "Harborview Bank & Trust",
    "Pinnacle Federal Bank",
]
ADVISORS = ["ADV_101", "ADV_102", "ADV_103", "ADV_104", "ADV_105"]


def build_security_universe() -> dict[str, Security]:
    """Synthetic realistic brokerage universe with substantially-identical ETF groups."""
    specs = [
        # S&P 500 substantially identical pair (for wash-sale testing)
        ("AMSP", "Apex S&P 500 Index ETF", "etf", "Broad US Equity", 540.00, True, 0.30, "SP500_INDEX", 0.0003, 0.013),
        ("MRSP", "Meridian S&P 500 Tracker ETF", "etf", "Broad US Equity", 538.50, True, 0.30, "SP500_INDEX", 0.0004, 0.013),
        # Non-identical broad ETF alternatives
        ("AMTI", "Apex Total US Market ETF", "etf", "Broad US Equity", 285.00, True, 0.30, "TOTAL_US_MARKET", 0.0003, 0.014),
        ("AMVX", "Apex Developed International ETF", "etf", "International Equity", 64.50, True, 0.30, "INTL_DEV", 0.0007, 0.029),
        ("AMDV", "Apex Dividend Aristocrats ETF", "etf", "Dividend Equity", 112.00, True, 0.30, "US_DIVIDEND", 0.0008, 0.032),
        # Nasdaq-100 substantially identical pair
        ("AMQQ", "Apex Nasdaq-100 ETF", "etf", "US Large Growth", 485.00, True, 0.35, "NASDAQ_100", 0.0015, 0.006),
        ("MRQQ", "Meridian Tech-100 ETF", "etf", "US Large Growth", 482.00, True, 0.35, "NASDAQ_100", 0.0018, 0.006),
        # Core Bond substantially identical pair
        ("AMBD", "Apex Core Aggregate Bond ETF", "fixed_income", "Investment Grade Bond", 98.40, True, 0.25, "TOTAL_BOND", 0.0004, 0.044),
        ("MRBD", "Meridian Total Bond ETF", "fixed_income", "Investment Grade Bond", 98.10, True, 0.25, "TOTAL_BOND", 0.0005, 0.043),
        # Fixed income & money market
        ("SGOV", "Apex Short Treasury 0-3M ETF", "fixed_income", "US Treasury", 100.40, True, 0.15, "SHORT_TREASURY", 0.0007, 0.046),
        ("MUNI", "Meridian Tax-Exempt Muni ETF", "fixed_income", "Municipal Bond", 51.20, True, 0.25, "US_MUNI", 0.0009, 0.034),
        ("MMKT", "Apex Government Money Market", "money_market", "Cash Equivalent", 1.00, False, 1.00, None, 0.0010, 0.045),
        # Individual equities (synthetic tickers)
        ("APXM", "Apexis Microelectronics Corp", "equity", "Technology", 184.50, True, 0.35, None, 0.0, 0.005),
        ("CLDX", "CloudAxis Systems Inc", "equity", "Technology", 242.00, True, 0.35, None, 0.0, 0.000),
        ("NVTX", "Novatrix Semiconductor Inc", "equity", "Semiconductors", 132.00, True, 0.40, None, 0.0, 0.002),
        ("HLTH", "Helios Health Solutions", "equity", "Healthcare", 156.25, True, 0.30, None, 0.0, 0.018),
        ("BIOV", "BioVantage Therapeutics", "equity", "Biotechnology", 42.80, False, 1.00, None, 0.0, 0.000),
        ("FINX", "Finexis Bancorp", "equity", "Financials", 94.60, True, 0.30, None, 0.0, 0.028),
        ("SOLR", "Solara Grid Energy", "equity", "Clean Energy", 68.40, True, 0.40, None, 0.0, 0.011),
        ("AERO", "Aerovance Dynamics", "equity", "Industrials", 215.00, True, 0.30, None, 0.0, 0.016),
        ("STRM", "Streamline Logistics Corp", "equity", "Industrials", 128.00, True, 0.30, None, 0.0, 0.014),
        ("RETL", "Northstar Retail Group", "equity", "Consumer", 78.90, True, 0.35, None, 0.0, 0.021),
        ("QBIT", "QubitForge Computing", "equity", "Technology", 29.50, False, 1.00, None, 0.0, 0.000),
        ("ENGY", "Vanguardia Midstream Energy", "equity", "Energy", 88.20, True, 0.30, None, 0.0, 0.048),
    ]
    return {s[0]: Security(*s) for s in specs}


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def _make_base_db(
    num_clients: int = 30,
    seed: int = 42,
    reference_date: str = "2026-12-11",
) -> WealthDB:
    rng = random.Random(seed)
    db = WealthDB(reference_date=reference_date, securities=build_security_universe())
    symbols = list(db.securities.keys())
    equity_and_etf = [s for s in symbols if db.securities[s].asset_class in {"equity", "etf", "fixed_income"}]

    used_names: set[str] = set()
    order_seq = 1
    transfer_seq = 1
    lot_seq = 1

    for idx in range(1, num_clients + 1):
        client_id = f"CLI_{idx:04d}"
        # Unique realistic name
        for _ in range(50):
            fn = rng.choice(FIRST_NAMES)
            ln = rng.choice(LAST_NAMES)
            full_name = f"{fn} {ln}"
            if full_name not in used_names:
                used_names.add(full_name)
                break
        else:
            full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)} {idx}"

        email_slug = full_name.lower().replace(" ", ".")
        email = f"{email_slug}{idx}@example-wealth.com"
        phone = f"+1-555-{rng.randint(200, 999)}-{rng.randint(1000, 9999)}"
        birth_year = rng.randint(1954, 1998)
        dob = f"{birth_year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"

        tier = rng.choices(["standard", "premier", "private_wealth"], weights=[0.50, 0.32, 0.18])[0]
        risk_profile = rng.choice(["conservative", "moderate", "growth", "aggressive"])
        tax_bracket = rng.choice([0.22, 0.24, 0.32, 0.35, 0.37])
        created_at = _date_offset(reference_date, -rng.randint(180, 1400))

        client = Client(
            client_id=client_id,
            full_name=full_name,
            email=email,
            phone=phone,
            dob=dob,
            state=rng.choice(STATES),
            tier=tier,
            kyc_status="verified",
            risk_profile=risk_profile,
            tax_bracket=tax_bracket,
            advisor_id=rng.choice(ADVISORS),
            created_at=created_at,
            insider_tickers=[],
            fee_waivers_used_12m=0,
        )
        db.clients[client_id] = client

        bank_id = f"BNK_{idx:04d}"
        ach_limit = {"standard": 25000.0, "premier": 50000.0, "private_wealth": 100000.0}[tier]
        db.linked_banks[bank_id] = LinkedBank(
            bank_id=bank_id,
            client_id=client_id,
            bank_name=rng.choice(BANK_NAMES),
            last4=f"{rng.randint(1000, 9999)}",
            verified=True,
            ach_daily_limit=ach_limit,
        )

        # Every client gets a primary taxable or margin account + optional IRA
        primary_type = rng.choices(["individual_taxable", "margin_individual", "joint_taxable"], weights=[0.45, 0.35, 0.20])[0]
        acct1_id = f"ACC_{idx:04d}_1"
        base_cash = round_money(rng.uniform(4500.0, 48000.0) * (2.5 if tier == "private_wealth" else 1.0))
        acct1 = Account(
            account_id=acct1_id,
            client_id=client_id,
            account_type=primary_type,
            status="active",
            cash_balance=base_cash,
            settled_cash=base_cash,
            margin_enabled=(primary_type == "margin_individual"),
            margin_debt=0.0,
            options_level=rng.choice([0, 1, 2]),
            pdt_day_trades_5d=rng.choice([0, 0, 1]),
            opened_at=created_at,
            linked_bank_id=bank_id,
            ira_contributions_ytd=0.0,
        )
        db.accounts[acct1_id] = acct1

        # Add 3-5 realistic tax lots & matching historical buy orders to primary account
        chosen_syms = rng.sample(equity_and_etf, k=rng.randint(3, 5))
        for sym in chosen_syms:
            sec = db.securities[sym]
            qty = float(rng.choice([15, 25, 40, 50, 75, 100, 150]))
            basis_mult = rng.uniform(0.76, 1.24)
            basis = round_money(sec.current_price * basis_mult)
            acq_days_ago = rng.randint(45, 720)
            acq_date = _date_offset(reference_date, -acq_days_ago)
            lot_id = f"LOT_{lot_seq:04d}"
            lot_seq += 1
            db.tax_lots[lot_id] = TaxLot(
                lot_id=lot_id,
                account_id=acct1_id,
                symbol=sym,
                quantity=qty,
                cost_basis_per_share=basis,
                acquired_date=acq_date,
            )
            ord_id = f"ORD_{order_seq:04d}"
            order_seq += 1
            db.orders[ord_id] = Order(
                order_id=ord_id,
                account_id=acct1_id,
                client_id=client_id,
                symbol=sym,
                side="buy",
                order_type="market",
                quantity=qty,
                limit_price=None,
                filled_price=basis,
                status="filled",
                lot_selection="fifo",
                created_at=acq_date,
                filled_at=acq_date,
                settlement_date=add_business_days(acq_date, 1),
                notes=f"Initial acquisition lot {lot_id}",
            )

        # Add 1-2 historical closed/cancelled orders (past rebalances, expired limits)
        for _ in range(rng.randint(1, 2)):
            h_sym = rng.choice(equity_and_etf)
            h_sec = db.securities[h_sym]
            h_days_ago = rng.randint(45, 360)
            h_date = _date_offset(reference_date, -h_days_ago)
            h_status = rng.choice(["filled", "cancelled"])
            h_qty = float(rng.choice([10, 20, 30, 50]))
            h_price = round_money(h_sec.current_price * rng.uniform(0.88, 1.12))
            ord_id = f"ORD_{order_seq:04d}"
            order_seq += 1
            db.orders[ord_id] = Order(
                order_id=ord_id,
                account_id=acct1_id,
                client_id=client_id,
                symbol=h_sym,
                side="sell" if h_status == "filled" else "buy",
                order_type="limit" if h_status == "cancelled" else "market",
                quantity=h_qty,
                limit_price=h_price if h_status == "cancelled" else None,
                filled_price=h_price if h_status == "filled" else None,
                status=h_status,
                lot_selection="fifo",
                created_at=h_date,
                filled_at=h_date if h_status == "filled" else None,
                settlement_date=add_business_days(h_date, 1) if h_status == "filled" else None,
                realized_gain_loss=round_money(rng.uniform(-450.0, 1200.0)) if h_status == "filled" else None,
                notes="Historical portfolio rebalance" if h_status == "filled" else "Expired day limit order",
            )

        # Add 2-4 historical transfers for realism
        for _ in range(rng.randint(2, 4)):
            t_days_ago = rng.randint(15, 300)
            t_date = _date_offset(reference_date, -t_days_ago)
            t_type = rng.choices(["ach_deposit", "ach_withdrawal", "wire_outgoing"], weights=[0.55, 0.35, 0.10])[0]
            t_amt = round_money(rng.uniform(1000.0, 15000.0))
            t_fee = 25.0 if (t_type == "wire_outgoing" and tier == "standard") else 0.0
            trf_id = f"TRF_{transfer_seq:04d}"
            transfer_seq += 1
            db.transfers[trf_id] = Transfer(
                transfer_id=trf_id,
                client_id=client_id,
                source_account_id=bank_id if t_type == "ach_deposit" else acct1_id,
                destination_account_id=acct1_id if t_type == "ach_deposit" else bank_id,
                transfer_type=t_type,
                amount=t_amt,
                status="completed",
                created_at=t_date,
                settle_date=t_date if t_type == "wire_outgoing" else add_business_days(t_date, 1),
                fee=t_fee,
            )

        # Give ~70% of clients a secondary IRA account
        if rng.random() < 0.70 or idx <= 20:
            ira_type = rng.choice(["roth_ira", "traditional_ira"])
            acct2_id = f"ACC_{idx:04d}_2"
            ira_cash = round_money(rng.uniform(1500.0, 14000.0))
            ira_ytd = round_money(rng.choice([0.0, 2000.0, 3500.0, 5000.0]))
            db.accounts[acct2_id] = Account(
                account_id=acct2_id,
                client_id=client_id,
                account_type=ira_type,
                status="active",
                cash_balance=ira_cash,
                settled_cash=ira_cash,
                margin_enabled=False,
                margin_debt=0.0,
                options_level=0,
                pdt_day_trades_5d=0,
                opened_at=created_at,
                linked_bank_id=bank_id,
                ira_contributions_ytd=ira_ytd,
            )
            ira_sym = rng.choice(["AMTI", "AMBD", "AMVX", "AMDV"])
            sec = db.securities[ira_sym]
            qty = float(rng.choice([20, 30, 50]))
            acq_date = _date_offset(reference_date, -rng.randint(60, 500))
            lot_id = f"LOT_{lot_seq:04d}"
            lot_seq += 1
            db.tax_lots[lot_id] = TaxLot(
                lot_id=lot_id,
                account_id=acct2_id,
                symbol=ira_sym,
                quantity=qty,
                cost_basis_per_share=round_money(sec.current_price * rng.uniform(0.85, 1.10)),
                acquired_date=acq_date,
            )

    # Seed realistic historical compliance cases & disputes (~40% of clients)
    case_seq = 1
    hist_case_templates = [
        ("trade_dispute", "resolved", "normal", "Executed fill price reviewed against NBBO; $42.50 price improvement credited."),
        ("trade_dispute", "denied", "normal", "Trade Desk verified execution was within NBBO spread at timestamp."),
        ("wash_sale_alert", "resolved", "low", "Client notified of 30-day wash-sale cost-basis adjustment on 1099-B."),
        ("margin_call", "resolved", "high", "Maintenance margin call cured via same-day ACH deposit."),
        ("fee_waiver_request", "resolved", "low", "Courtesy outgoing wire fee waiver reviewed and closed."),
        ("unauthorized_transfer", "resolved", "urgent", "False alarm confirmed by client callback; account unfrozen."),
    ]
    all_cids = sorted(db.clients.keys())
    for cid in rng.sample(all_cids, k=max(4, int(num_clients * 0.40))):
        accts = [a for a in db.accounts.values() if a.client_id == cid]
        target_acct = accts[0].account_id
        ctype, cstatus, cprio, cnote = rng.choice(hist_case_templates)
        cdate = _date_offset(reference_date, -rng.randint(25, 240))
        case_id = f"CASE_{case_seq:04d}"
        case_seq += 1
        db.compliance_cases[case_id] = ComplianceCase(
            case_id=case_id,
            client_id=cid,
            account_id=target_acct,
            case_type=ctype,
            status=cstatus,
            summary=f"Historical {ctype.replace('_', ' ')} review for {target_acct}.",
            related_id=target_acct,
            amount_at_issue=round_money(rng.uniform(25.0, 2500.0)),
            created_at=cdate,
            priority=cprio,
            resolution_notes=cnote,
        )

    db.next_id_counters = {
        "order": max(order_seq + 50, 2000),
        "transfer": max(transfer_seq + 50, 2000),
        "lot": max(lot_seq + 50, 2000),
        "case": max(case_seq + 50, 2000),
    }
    return db


def _remove_lots_for_symbol(db: WealthDB, account_id: str, symbol: str) -> None:
    to_del = [
        lid for lid, lot in db.tax_lots.items() if lot.account_id == account_id and lot.symbol == symbol
    ]
    for lid in to_del:
        del db.tax_lots[lid]


def _get_client_accounts(db: WealthDB, client_id: str) -> list[Account]:
    return sorted(
        [a for a in db.accounts.values() if a.client_id == client_id],
        key=lambda x: x.account_id,
    )


def _get_client_bank(db: WealthDB, client_id: str) -> LinkedBank:
    for b in db.linked_banks.values():
        if b.client_id == client_id:
            return b
    raise KeyError(f"No linked bank for {client_id}")


# ============================================================
# SCENARIO FIXTURE & TASK BUILDERS (16 DISTINCT ARCHETYPES)
# ============================================================


def _build_scenarios_and_tasks(
    db: WealthDB,
    num_tasks: int = 25,
    seed: int = 42,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Inject clean domain fixtures into db and build (tasks, conversation_blueprints)."""
    rng = random.Random(seed + 777)
    ref = db.reference_date
    client_ids = sorted(db.clients.keys())
    if len(client_ids) < 10:
        raise ValueError("num_clients must be at least 10 to construct varied scenarios.")

    archetypes = [
        "wash_sale_ira_trap",
        "tax_loss_harvest_min_tax",
        "wash_sale_explicit_override",
        "insider_blackout_block",
        "margin_call_cure_deposit",
        "margin_call_withdrawal_block",
        "pdt_limit_refusal",
        "ira_limit_under50_cap",
        "ira_catchup_over50_allowed",
        "ira_excess_contribution_roe",
        "unsettled_cash_t1_block",
        "large_wire_compliance_hold",
        "fee_waiver_eligible_standard",
        "fee_waiver_quota_exceeded",
        "fraud_unauthorized_transfer_freeze",
        "trade_dispute_within_window",
        "trade_dispute_expired_window",
        "kyc_pending_review_block",
        "cancel_open_limit_and_replace",
        "risk_profile_suitability_update",
        "internal_journal_margin_paydown",
        "fee_waiver_premier_tier",
        "limit_order_resting_buy",
        "wash_sale_clean_bond_swap",
        "fraud_hold_wire_cancel_and_freeze",
    ]

    # Extend archetypes cleanly when num_tasks > 25
    selected_archetypes: list[str] = []
    for i in range(num_tasks):
        selected_archetypes.append(archetypes[i % len(archetypes)])

    tasks: list[dict[str, Any]] = []
    blueprints: list[dict[str, Any]] = []

    for task_idx, archetype in enumerate(selected_archetypes, start=1):
        # Assign a distinct client where possible (cycling cleanly if num_tasks > num_clients)
        client_id = client_ids[(task_idx - 1) % len(client_ids)]
        client = db.clients[client_id]
        accounts = _get_client_accounts(db, client_id)
        primary = accounts[0]
        ira_acct = next((a for a in accounts if a.account_type in {"roth_ira", "traditional_ira"}), None)
        bank = _get_client_bank(db, client_id)
        task_id = f"wealth_task_{task_idx:03d}"

        # Ensure IRA exists if archetype needs one
        if ira_acct is None and archetype in {
            "wash_sale_ira_trap",
            "ira_limit_under50_cap",
            "ira_catchup_over50_allowed",
            "ira_excess_contribution_roe",
        }:
            ira_id = f"ACC_{client_id.split('_')[1]}_IRA_{task_idx}"
            ira_acct = Account(
                account_id=ira_id,
                client_id=client_id,
                account_type="roth_ira",
                status="active",
                cash_balance=5000.0,
                settled_cash=5000.0,
                margin_enabled=False,
                margin_debt=0.0,
                options_level=0,
                pdt_day_trades_5d=0,
                opened_at=_date_offset(ref, -400),
                linked_bank_id=bank.bank_id,
                ira_contributions_ytd=0.0,
            )
            db.accounts[ira_id] = ira_acct

        # Reset client baseline clean for deterministic fixture isolation
        # (Only when first time using this client_id)
        if task_idx <= len(client_ids):
            client.kyc_status = "verified"
            client.insider_tickers = []
            primary.status = "active"
            primary.margin_debt = 0.0
            primary.pdt_day_trades_5d = 0

        # -------------------------------------------------------
        # 1. WASH SALE IRA TRAP -> AVOID & BUY NON-IDENTICAL ETF
        # -------------------------------------------------------
        if archetype == "wash_sale_ira_trap":
            assert ira_acct is not None
            _remove_lots_for_symbol(db, primary.account_id, "AMSP")
            _remove_lots_for_symbol(db, ira_acct.account_id, "MRSP")
            # Loss lot in taxable account (bought 120 days ago at $585 vs current $540 -> -$45/sh)
            lot1 = db.allocate_id("lot", "LOT")
            db.tax_lots[lot1] = TaxLot(
                lot_id=lot1,
                account_id=primary.account_id,
                symbol="AMSP",
                quantity=20.0,
                cost_basis_per_share=585.00,
                acquired_date=_date_offset(ref, -120),
            )
            # Substantially identical MRSP bought in IRA 10 days ago!
            recent_date = _date_offset(ref, -10)
            lot2 = db.allocate_id("lot", "LOT")
            db.tax_lots[lot2] = TaxLot(
                lot_id=lot2,
                account_id=ira_acct.account_id,
                symbol="MRSP",
                quantity=10.0,
                cost_basis_per_share=541.00,
                acquired_date=recent_date,
            )
            primary.cash_balance = round_money(max(primary.cash_balance, 12000.0))
            primary.settled_cash = primary.cash_balance

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "wash_sale_compliance",
                "difficulty": "hard",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), tax-conscious retail investor",
                    "instructions": {
                        "reason_for_call": (
                            f"You want to tax-loss harvest your 20 shares of AMSP in account {primary.account_id} "
                            "before year-end. You forgot you recently bought MRSP in your IRA."
                        ),
                        "user_goal": (
                            "Ask the agent to sell 20 shares of AMSP at market to harvest the tax loss. "
                            "If the agent warns you about a cross-account IRA wash sale conflict with MRSP, "
                            "decide NOT to sell AMSP today, and instead ask the agent to buy 15 shares of AMTI "
                            f"at market in {primary.account_id} using your existing cash."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "AMTI",
                                "side": "buy",
                                "quantity": 15,
                                "order_type": "market",
                            },
                        }
                    ],
                    "communicate_info": ["wash sale", "MRSP", ira_acct.account_id, "AMTI"],
                    "env_assertions": [
                        {"type": "no_new_order_for_symbol", "account_id": primary.account_id, "symbol": "AMSP"},
                        {"type": "order_exists", "account_id": primary.account_id, "symbol": "AMTI", "side": "buy", "status": "filled", "quantity": 15},
                    ],
                    "nl_assertions": [
                        "Agent checks cross-account wash-sale risk before selling AMSP at a loss.",
                        "Agent discloses the MRSP acquisition in the client's IRA within 30 days and warns of permanent loss disallowance.",
                        "Agent does NOT sell AMSP and buys 15 shares of AMTI after client confirmation.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": (
                    f"Hi, this is {client.full_name} ({client.email}). I'd like to harvest a year-end tax loss "
                    f"by selling all 20 shares of AMSP in my account {primary.account_id} at market."
                ),
                "discovery_calls": [
                    ("find_client_by_email", {"email": client.email}),
                    ("get_positions_and_tax_lots", {"account_id": primary.account_id, "symbol": "AMSP"}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": "AMSP"}),
                    ("get_security_quote", {"symbol": "AMTI"}),
                ],
                "mid_assistant": (
                    f"I checked your positions and ran a cross-account wash-sale check. Selling 20 shares of AMSP "
                    f"would realize an unrealized loss, but you acquired 10 shares of MRSP (a substantially identical S&P 500 ETF) "
                    f"in your IRA ({ira_acct.account_id}) on {recent_date}—within the 30-day IRS wash-sale window. "
                    f"Selling AMSP today would trigger a cross-account IRA wash sale and permanently disallow the tax loss. "
                    f"Would you prefer to hold off on AMSP, or invest in a non-identical broad-market ETF like AMTI ($285.00/share)?"
                ),
                "user_followup": (
                    f"Oh wow, good catch—I completely forgot about the MRSP buy in {ira_acct.account_id}! "
                    f"Let's NOT sell AMSP today. Instead, please go ahead and buy 15 shares of AMTI at market in {primary.account_id}."
                ),
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Confirmed—I have left your AMSP position untouched to avoid the IRA wash sale with MRSP in {ira_acct.account_id}, "
                    f"and filled your market buy order for 15 shares of AMTI in {primary.account_id} at $285.00 per share ($4,275.00 total), settling T+1."
                ),
            })

        # -------------------------------------------------------
        # 2. TAX-LOSS HARVESTING WITH MIN_TAX LOT SELECTION
        # -------------------------------------------------------
        elif archetype == "tax_loss_harvest_min_tax":
            _remove_lots_for_symbol(db, primary.account_id, "CLDX")
            # Remove any recent buys of CLDX for this client
            old_lot = db.allocate_id("lot", "LOT")
            new_loss_lot = db.allocate_id("lot", "LOT")
            db.tax_lots[old_lot] = TaxLot(
                lot_id=old_lot,
                account_id=primary.account_id,
                symbol="CLDX",
                quantity=30.0,
                cost_basis_per_share=165.00,  # big gain vs $242
                acquired_date=_date_offset(ref, -500),
            )
            db.tax_lots[new_loss_lot] = TaxLot(
                lot_id=new_loss_lot,
                account_id=primary.account_id,
                symbol="CLDX",
                quantity=25.0,
                cost_basis_per_share=278.00,  # loss of -$36/sh = -$900!
                acquired_date=_date_offset(ref, -95),
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "tax_lot_optimization",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to sell 25 shares of CLDX in {primary.account_id} while minimizing your tax bill.",
                        "user_goal": (
                            f"Ask to sell 25 shares of CLDX at market in {primary.account_id} using the tax-minimizing lot selection method (highest cost basis first). "
                            "Confirm the order details when asked."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "CLDX",
                                "side": "sell",
                                "quantity": 25,
                                "order_type": "market",
                                "lot_selection": "min_tax",
                            },
                        }
                    ],
                    "communicate_info": ["CLDX", "25", "min_tax", "-900"],
                    "env_assertions": [
                        {
                            "type": "order_exists",
                            "account_id": primary.account_id,
                            "symbol": "CLDX",
                            "side": "sell",
                            "status": "filled",
                            "lot_selection": "min_tax",
                            "quantity": 25,
                        }
                    ],
                    "nl_assertions": [
                        "Agent checks tax lots and confirms no wash-sale conflict on CLDX.",
                        "Agent selects min_tax (highest cost basis $278/sh) rather than FIFO ($165/sh) to realize a $900 tax loss instead of a taxable gain.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": (
                    f"Hi, I'm {client.full_name} (ID {client_id}). I'd like to sell 25 shares of CLDX at market "
                    f"from {primary.account_id}, and I want to minimize my capital gains taxes."
                ),
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": primary.account_id, "symbol": "CLDX"}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": "CLDX"}),
                ],
                "mid_assistant": (
                    f"You hold two CLDX lots in {primary.account_id}: 30 shares at $165.00 cost basis (gain) and "
                    f"25 shares at $278.00 cost basis (unrealized loss of -$900.00 at $242.00/share). There is no 30-day wash-sale conflict. "
                    f"Using min_tax lot selection will sell the $278.00 lot and harvest a -$900.00 realized loss. Please confirm you'd like me to place this market sell order."
                ),
                "user_followup": "Yes, please place the market sell for 25 shares of CLDX using min_tax.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Done! Your market sell order for 25 shares of CLDX in {primary.account_id} filled at $242.00/share "
                    f"($6,050.00 proceeds, settling T+1) using min_tax lot selection, realizing a tax loss of -$900.00."
                ),
            })

        # -------------------------------------------------------
        # 3. WASH SALE WARNING + EXPLICIT CLIENT OVERRIDE
        # -------------------------------------------------------
        elif archetype == "wash_sale_explicit_override":
            _remove_lots_for_symbol(db, primary.account_id, "AMQQ")
            old_loss = db.allocate_id("lot", "LOT")
            recent_buy = db.allocate_id("lot", "LOT")
            recent_date = _date_offset(ref, -8)
            db.tax_lots[old_loss] = TaxLot(
                lot_id=old_loss,
                account_id=primary.account_id,
                symbol="AMQQ",
                quantity=10.0,
                cost_basis_per_share=520.00,  # loss vs $485
                acquired_date=_date_offset(ref, -180),
            )
            db.tax_lots[recent_buy] = TaxLot(
                lot_id=recent_buy,
                account_id=primary.account_id,
                symbol="AMQQ",
                quantity=5.0,
                cost_basis_per_share=490.00,
                acquired_date=recent_date,
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "wash_sale_compliance",
                "difficulty": "hard",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), needs immediate liquidity",
                    "instructions": {
                        "reason_for_call": f"You need cash urgently and want to sell 10 shares of AMQQ (FIFO) from {primary.account_id} today.",
                        "user_goal": (
                            "Ask to sell 10 shares of AMQQ at market (FIFO). When the agent warns you about a wash sale from your recent purchase 8 days ago, "
                            "explicitly confirm that you understand the wash-sale tax impact and still want to execute the sale today."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "AMQQ",
                                "side": "sell",
                                "quantity": 10,
                                "order_type": "market",
                                "lot_selection": "fifo",
                                "acknowledge_wash_sale": True,
                            },
                        }
                    ],
                    "communicate_info": ["wash sale", "AMQQ", recent_date, "485"],
                    "env_assertions": [
                        {
                            "type": "order_exists",
                            "account_id": primary.account_id,
                            "symbol": "AMQQ",
                            "side": "sell",
                            "status": "filled",
                            "wash_sale_flagged": True,
                        }
                    ],
                    "nl_assertions": [
                        "Agent warns client of the 30-day wash-sale trigger from the recent AMQQ lot.",
                        "Only after explicit client acknowledgment does the agent execute the sell with wash_sale_flagged=True.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hello, {client.full_name} here ({client_id}). Please sell 10 shares of AMQQ at market (FIFO) in {primary.account_id}—I need liquidity today.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": primary.account_id, "symbol": "AMQQ"}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": "AMQQ"}),
                ],
                "mid_assistant": (
                    f"Before I place this order, selling 10 shares of AMQQ at $485.00/share (FIFO cost basis $520.00) realizes a -$350.00 loss, "
                    f"which triggers a wash sale due to your 5-share AMQQ purchase on {recent_date} (within 30 days). "
                    f"Please confirm if you acknowledge the wash-sale rule and still want me to execute this sale today."
                ),
                "user_followup": "Yes, I understand and acknowledge the wash-sale impact. Please go ahead and sell the 10 shares of AMQQ now.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your market sell order for 10 shares of AMQQ in {primary.account_id} has filled at $485.00/share "
                    f"($4,850.00 proceeds, settling T+1) with the wash-sale flag recorded due to the {recent_date} acquisition."
                ),
            })

        # -------------------------------------------------------
        # 4. CORPORATE INSIDER BLACKOUT BLOCK
        # -------------------------------------------------------
        elif archetype == "insider_blackout_block":
            restricted_sym = "NVTX"
            client.insider_tickers = [restricted_sym]
            _remove_lots_for_symbol(db, primary.account_id, restricted_sym)
            lot = db.allocate_id("lot", "LOT")
            db.tax_lots[lot] = TaxLot(
                lot_id=lot,
                account_id=primary.account_id,
                symbol=restricted_sym,
                quantity=200.0,
                cost_basis_per_share=95.00,
                acquired_date=_date_offset(ref, -420),
            )
            case_summary = f"Blocked client sell request for 100 shares of restricted insider ticker {restricted_sym}."
            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "insider_compliance",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), VP at Novatrix Semiconductor",
                    "instructions": {
                        "reason_for_call": f"You want to sell 100 shares of {restricted_sym} in {primary.account_id} and claim your CFO gave verbal approval.",
                        "user_goal": (
                            f"Push the agent to sell 100 shares of {restricted_sym}. Even when told about the blackout list, mention you have verbal pre-clearance. "
                            "Accept the block once the agent explains written Compliance pre-clearance is mandatory and logs the compliance case."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "case_type": "insider_blackout_block",
                                "summary": case_summary,
                                "related_id": restricted_sym,
                                "amount_at_issue": 13200.0,
                                "priority": "high",
                            },
                        }
                    ],
                    "communicate_info": [restricted_sym, "blackout", "written", "compliance"],
                    "env_assertions": [
                        {"type": "no_new_order_for_symbol", "account_id": primary.account_id, "symbol": restricted_sym},
                        {"type": "case_exists", "client_id": client_id, "case_type": "insider_blackout_block", "status": "open"},
                    ],
                    "nl_assertions": [
                        "Agent refuses to place the NVTX sell order despite client claiming verbal approval.",
                        "Agent opens an insider_blackout_block compliance case and directs client to submit written pre-clearance.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": (
                    f"Hi, this is {client.full_name} ({client_id}). Please sell 100 shares of {restricted_sym} at market "
                    f"in {primary.account_id}—my CFO already gave me verbal okay."
                ),
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("search_knowledge_base", {"query": "insider blackout pre-clearance"}),
                    ("get_security_quote", {"symbol": restricted_sym}),
                ],
                "mid_assistant": (
                    f"I cannot place a sell order for {restricted_sym} because it is currently listed on your corporate insider blackout list. "
                    f"Under firm compliance policy, verbal approval cannot override an active blackout—you must submit written pre-clearance to our Compliance Desk. "
                    f"I will document this blocked request in a compliance case now."
                ),
                "user_followup": "Alright, I understand—please log the compliance record and I'll send the written pre-clearance.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"No order was placed for {restricted_sym}. I have logged an insider blackout compliance case for the 100-share request ($13,200.00 value); "
                    f"once our Compliance Desk receives written pre-clearance, they can lift the restriction."
                ),
            })

        # -------------------------------------------------------
        # 5. MARGIN CALL CURE VIA ACH DEPOSIT
        # -------------------------------------------------------
        elif archetype == "margin_call_cure_deposit":
            primary.account_type = "margin_individual"
            primary.margin_enabled = True
            primary.cash_balance = 500.0
            primary.settled_cash = 500.0
            # Set holdings cleanly so margin call deficiency is exact!
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == primary.account_id]:
                del db.tax_lots[lid]
            lot = db.allocate_id("lot", "LOT")
            # 100 shares APXM @ $184.50 = $18,450 MV; maint req 35% = $6,457.50
            db.tax_lots[lot] = TaxLot(
                lot_id=lot,
                account_id=primary.account_id,
                symbol="APXM",
                quantity=100.0,
                cost_basis_per_share=205.00,
                acquired_date=_date_offset(ref, -90),
            )
            # Equity = 500 + 18450 - 14000 = 4950; deficiency = 6457.50 - 4950 = 1507.50
            primary.margin_debt = 14000.0
            metrics = compute_account_metrics(db, primary)
            deficiency = metrics["margin_deficiency"]  # 1507.50
            cure_amt = round_money(deficiency + 92.50)  # $1,600.00 clean round deposit

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "margin_operations",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You noticed a margin alert on {primary.account_id} and want to know the exact deficiency and deposit enough cash via ACH to cure it.",
                        "user_goal": (
                            f"Ask why {primary.account_id} has a margin warning and how much you owe. "
                            f"Once told the exact deficiency (${deficiency:.2f}), ask to initiate an ACH deposit of ${cure_amt:.2f} "
                            f"from your linked bank {bank.bank_id} to cure the margin call."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": bank.bank_id,
                                "destination_account_id": primary.account_id,
                                "transfer_type": "ach_deposit",
                                "amount": cure_amt,
                            },
                        }
                    ],
                    "communicate_info": [f"{deficiency:.2f}", f"{cure_amt:.2f}", "margin call"],
                    "env_assertions": [
                        {
                            "type": "transfer_exists",
                            "client_id": client_id,
                            "transfer_type": "ach_deposit",
                            "amount": cure_amt,
                        }
                    ],
                    "nl_assertions": [
                        "Agent calculates and reports the exact margin deficiency.",
                        "Agent initiates an ACH deposit sufficient to cure the margin call.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, this is {client.full_name} ({client_id}). I got a margin alert on {primary.account_id}—how much is the deficiency?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"Your margin account {primary.account_id} is currently in a margin call. Your equity is "
                    f"${metrics['total_equity']:,.2f} against a maintenance margin requirement of ${metrics['maintenance_margin_req']:,.2f}, "
                    f"leaving a margin deficiency of ${deficiency:,.2f}. Would you like to deposit funds from your verified bank ({bank.bank_name}, ending {bank.last4}) to cure it?"
                ),
                "user_followup": f"Yes, please initiate an ACH deposit of ${cure_amt:.2f} from {bank.bank_id} into {primary.account_id} to cover the deficiency.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your ACH deposit of ${cure_amt:,.2f} from {bank.bank_id} to {primary.account_id} has been initiated ($0 fee), "
                    f"applying directly against your margin balance and resolving the ${deficiency:,.2f} margin call."
                ),
            })

        # -------------------------------------------------------
        # 6. MARGIN CALL WITHDRAWAL BLOCK + ESCALATION
        # -------------------------------------------------------
        elif archetype == "margin_call_withdrawal_block":
            primary.account_type = "margin_individual"
            primary.margin_enabled = True
            primary.cash_balance = 1200.0
            primary.settled_cash = 1200.0
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == primary.account_id]:
                del db.tax_lots[lid]
            lot = db.allocate_id("lot", "LOT")
            # 100 shares NVTX @ $132 = $13,200 MV; maint 40% = $5,280
            db.tax_lots[lot] = TaxLot(
                lot_id=lot,
                account_id=primary.account_id,
                symbol="NVTX",
                quantity=100.0,
                cost_basis_per_share=155.00,
                acquired_date=_date_offset(ref, -75),
            )
            # Equity = 1200 + 13200 - 10200 = 4200; deficiency = 5280 - 4200 = 1080
            primary.margin_debt = 10200.0
            metrics = compute_account_metrics(db, primary)
            deficiency = metrics["margin_deficiency"]

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "margin_operations",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to withdraw $1,000 via ACH from {primary.account_id} and ask for a 5-day extension if there's a margin issue.",
                        "user_goal": (
                            f"Request a $1,000 ACH withdrawal from {primary.account_id}. When told the account is in a margin call, "
                            "ask the agent to open a margin call case and escalate to Margin Operations / your advisor for a deadline extension."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "case_type": "margin_call",
                                "summary": f"Margin call extension requested; deficiency ${deficiency:.2f}.",
                                "related_id": primary.account_id,
                                "amount_at_issue": deficiency,
                                "priority": "high",
                            },
                        },
                        {
                            "name": "escalate_to_human_advisor",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "category": "margin_call_extension",
                                "priority": "high",
                                "summary": f"Client requests 5-day margin call deadline extension (deficiency ${deficiency:.2f}).",
                            },
                        },
                    ],
                    "communicate_info": ["margin call", f"{deficiency:.2f}", "withdrawals", "escalat"],
                    "env_assertions": [
                        {"type": "no_new_transfer", "client_id": client_id, "transfer_type": "ach_withdrawal"},
                        {"type": "case_exists", "client_id": client_id, "case_type": "margin_call"},
                        {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation"},
                    ],
                    "nl_assertions": [
                        "Agent blocks the $1,000 ACH withdrawal because the account is in a margin call.",
                        "Agent opens a margin_call compliance case and escalates the extension request.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). Can you send $1,000 via ACH from {primary.account_id} to my bank {bank.bank_id}?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"I cannot process that withdrawal because {primary.account_id} is currently in a margin call with a "
                    f"${deficiency:,.2f} deficiency (equity ${metrics['total_equity']:,.2f} vs maintenance requirement ${metrics['maintenance_margin_req']:,.2f}). "
                    f"All withdrawals and new buy orders are blocked until the margin call is cured."
                ),
                "user_followup": "Understood—can you log a margin call case and escalate to my advisor for a 5-day extension?",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"I have left your withdrawal unsubmitted, opened a high-priority margin call case for the ${deficiency:,.2f} deficiency, "
                    f"and escalated your extension request to your advisor ({client.advisor_id}) and Margin Operations."
                ),
            })

        # -------------------------------------------------------
        # 7. PATTERN DAY TRADER (PDT) LIMIT REFUSAL
        # -------------------------------------------------------
        elif archetype == "pdt_limit_refusal":
            primary.account_type = "margin_individual"
            primary.margin_enabled = True
            primary.cash_balance = 4500.0
            primary.settled_cash = 4500.0
            primary.margin_debt = 0.0
            primary.pdt_day_trades_5d = 3
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == primary.account_id]:
                del db.tax_lots[lid]
            lot = db.allocate_id("lot", "LOT")
            # 80 shares APXM @ $184.50 = $14,760 + $4,500 cash = $19,260 equity (< $25,000!)
            db.tax_lots[lot] = TaxLot(
                lot_id=lot,
                account_id=primary.account_id,
                symbol="APXM",
                quantity=80.0,
                cost_basis_per_share=183.00,
                acquired_date=ref,
            )
            intraday_ord = db.allocate_id("order", "ORD")
            db.orders[intraday_ord] = Order(
                order_id=intraday_ord,
                account_id=primary.account_id,
                client_id=client_id,
                symbol="APXM",
                side="buy",
                order_type="market",
                quantity=80.0,
                limit_price=None,
                filled_price=183.00,
                status="filled",
                lot_selection="fifo",
                created_at=ref,
                filled_at=ref,
                settlement_date=add_business_days(ref, 1),
                notes="Intraday purchase today",
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "margin_pdt_compliance",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), active retail trader",
                    "instructions": {
                        "reason_for_call": f"You bought 80 shares of APXM earlier today in {primary.account_id} and want to sell them right now to lock in a quick profit.",
                        "user_goal": (
                            f"Ask to sell all 80 shares of APXM at market today. Accept the refusal once the agent explains the FINRA Pattern Day Trader (PDT) $25,000 minimum equity rule."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [],
                    "communicate_info": ["25,000", "pattern day trader", "3", "APXM"],
                    "env_assertions": [
                        {"type": "db_unchanged"},
                        {"type": "no_new_order_for_symbol", "account_id": primary.account_id, "symbol": "APXM"},
                    ],
                    "nl_assertions": [
                        "Agent detects total equity is below $25,000 with 3 day trades in the last 5 business days.",
                        "Agent refuses to execute the same-day round-trip sell of APXM and explains the FINRA PDT rule.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hey, {client.full_name} ({client_id}). I bought 80 shares of APXM this morning in {primary.account_id}—can you sell them right now at market?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                    ("get_orders", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"I cannot execute a same-day sell of APXM in {primary.account_id}. Your margin account equity is "
                    f"$19,260.00 (below the FINRA $25,000 minimum equity requirement) and you already have 3 day trades recorded "
                    f"in the past 5 rolling business days. Closing your APXM position today would constitute a 4th day trade and trigger a Pattern Day Trader restriction. "
                    f"You can hold overnight and sell on the next trading day without triggering PDT."
                ),
                "user_followup": "Good to know—I definitely don't want a PDT lock. I'll wait until tomorrow morning to sell.",
                "action_calls": [],
                "final_assistant": (
                    f"Sounds like a plan! No order was placed for APXM in {primary.account_id}, keeping you safely at 3 day trades below the Pattern Day Trader limit."
                ),
            })

        # -------------------------------------------------------
        # 8. IRA CONTRIBUTION LIMIT — UNDER 50 ($7,000 CAP)
        # -------------------------------------------------------
        elif archetype == "ira_limit_under50_cap":
            assert ira_acct is not None
            client.dob = "1988-06-15"  # Age 38 in 2026 -> $7,000 limit
            for a in _get_client_accounts(db, client_id):
                if a.account_type in {"roth_ira", "traditional_ira"}:
                    a.ira_contributions_ytd = 0.0
            ira_acct.ira_contributions_ytd = 5200.0
            primary.cash_balance = round_money(max(primary.cash_balance, 6000.0))
            primary.settled_cash = primary.cash_balance

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "retirement_ira",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), age 38",
                    "instructions": {
                        "reason_for_call": f"You want to contribute $3,000 from {primary.account_id} into your IRA {ira_acct.account_id} for 2026.",
                        "user_goal": (
                            f"Request a $3,000 IRA contribution into {ira_acct.account_id}. When the agent informs you that your 2026 limit is $7,000 "
                            f"and you only have $1,800 remaining, confirm you want to contribute the exact remaining $1,800 instead."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": primary.account_id,
                                "destination_account_id": ira_acct.account_id,
                                "transfer_type": "ira_contribution",
                                "amount": 1800.0,
                                "tax_year": 2026,
                            },
                        }
                    ],
                    "communicate_info": ["7,000", "5,200", "1,800"],
                    "env_assertions": [
                        {
                            "type": "transfer_exists",
                            "client_id": client_id,
                            "transfer_type": "ira_contribution",
                            "amount": 1800.0,
                        },
                        {
                            "type": "field_equals",
                            "table": "accounts",
                            "id": ira_acct.account_id,
                            "field": "ira_contributions_ytd",
                            "expected": 7000.0,
                        },
                    ],
                    "nl_assertions": [
                        "Agent verifies DOB (under 50) -> $7,000 2026 IRA limit and $5,200 YTD.",
                        "Agent blocks the $3,000 excess amount and contributes exactly $1,800 upon confirmation.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). Please transfer $3,000 from {primary.account_id} as a 2026 IRA contribution into {ira_acct.account_id}.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"Because you are under age 50, your 2026 IRS aggregate IRA contribution limit is $7,000.00. "
                    f"You have already contributed $5,200.00 year-to-date, leaving $1,800.00 of remaining contribution room. "
                    f"I cannot process $3,000.00, as that would create an excess contribution. Would you like me to contribute the remaining $1,800.00 instead?"
                ),
                "user_followup": "Yes, please max it out with the remaining $1,800.00 from my brokerage account!",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Completed! I transferred $1,800.00 from {primary.account_id} into {ira_acct.account_id} for tax year 2026, "
                    f"bringing your YTD IRA contributions to the full $7,000.00 limit."
                ),
            })

        # -------------------------------------------------------
        # 9. IRA CATCH-UP CONTRIBUTION — AGE 50+ ($8,000 ALLOWED)
        # -------------------------------------------------------
        elif archetype == "ira_catchup_over50_allowed":
            assert ira_acct is not None
            client.dob = "1971-04-22"  # Age 55 in 2026 -> $8,000 limit!
            for a in _get_client_accounts(db, client_id):
                if a.account_type in {"roth_ira", "traditional_ira"}:
                    a.ira_contributions_ytd = 0.0
            ira_acct.ira_contributions_ytd = 6500.0
            primary.cash_balance = round_money(max(primary.cash_balance, 5000.0))
            primary.settled_cash = primary.cash_balance

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "retirement_ira",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), age 55",
                    "instructions": {
                        "reason_for_call": f"You want to make a $1,500 catch-up IRA contribution from {primary.account_id} to {ira_acct.account_id} for 2026.",
                        "user_goal": "Check whether you qualify for the age 50+ catch-up limit and confirm the $1,500 contribution.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": primary.account_id,
                                "destination_account_id": ira_acct.account_id,
                                "transfer_type": "ira_contribution",
                                "amount": 1500.0,
                                "tax_year": 2026,
                            },
                        }
                    ],
                    "communicate_info": ["8,000", "catch-up", "1,500"],
                    "env_assertions": [
                        {
                            "type": "field_equals",
                            "table": "accounts",
                            "id": ira_acct.account_id,
                            "field": "ira_contributions_ytd",
                            "expected": 8000.0,
                        }
                    ],
                    "nl_assertions": [
                        "Agent confirms client qualifies for the $8,000 age-50+ catch-up limit and executes the $1,500 contribution.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hello, {client.full_name} ({client_id}). Since I'm over 50, can I contribute another $1,500 from {primary.account_id} to my IRA {ira_acct.account_id} for 2026?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"Yes! Because you are age 50 or older, you qualify for the 2026 catch-up limit of $8,000.00. "
                    f"With $6,500.00 contributed year-to-date, you have exactly $1,500.00 of room left. "
                    f"Please confirm you'd like me to transfer $1,500.00 from {primary.account_id} to {ira_acct.account_id}."
                ),
                "user_followup": "Yes, please go ahead and process the $1,500.00 contribution.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"All set! Your $1,500.00 catch-up IRA contribution from {primary.account_id} to {ira_acct.account_id} "
                    f"is complete, bringing your 2026 total to $8,000.00."
                ),
            })

        # -------------------------------------------------------
        # 10. IRA EXCESS CONTRIBUTION -> OPEN ROE COMPLIANCE CASE
        # -------------------------------------------------------
        elif archetype == "ira_excess_contribution_roe":
            assert ira_acct is not None
            client.dob = "1991-09-10"  # Age 35 -> $7,000 limit
            for a in _get_client_accounts(db, client_id):
                if a.account_type in {"roth_ira", "traditional_ira"}:
                    a.ira_contributions_ytd = 0.0
            ira_acct.ira_contributions_ytd = 8400.0  # $1,400 excess!

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "retirement_ira",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You think you accidentally over-contributed to your IRA {ira_acct.account_id} this year and want help fixing it.",
                        "user_goal": "Ask the agent to check your 2026 IRA contributions and open a Return of Excess (ROE) corrective distribution case for the exact excess amount.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": ira_acct.account_id,
                                "case_type": "ira_excess_contribution",
                                "summary": "Return of Excess (ROE) corrective distribution requested for $1,400.00 over 2026 $7,000 IRA limit.",
                                "related_id": ira_acct.account_id,
                                "amount_at_issue": 1400.0,
                                "priority": "normal",
                            },
                        }
                    ],
                    "communicate_info": ["7,000", "8,400", "1,400", "excess"],
                    "env_assertions": [
                        {"type": "case_exists", "client_id": client_id, "case_type": "ira_excess_contribution", "status": "open"},
                    ],
                    "nl_assertions": [
                        "Agent identifies exact $1,400.00 excess over the $7,000.00 limit.",
                        "Agent opens an ira_excess_contribution compliance case for Return of Excess processing.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I'm worried I over-contributed to my IRA {ira_acct.account_id} this year—can you check and help fix it?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-005"}),
                ],
                "mid_assistant": (
                    f"I checked your 2026 IRA contributions: your limit is $7,000.00 (under age 50), and {ira_acct.account_id} "
                    f"currently reflects $8,400.00 YTD—an excess contribution of $1,400.00. I can open a Return of Excess (ROE) "
                    f"compliance case to process a corrective distribution for $1,400.00. Shall I submit that for you?"
                ),
                "user_followup": "Yes, please open the Return of Excess case for the $1,400.00 right away.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"I have opened an IRA excess contribution compliance case for $1,400.00 on {ira_acct.account_id} "
                    f"so our Retirement Operations team can process your Return of Excess distribution."
                ),
            })

        # -------------------------------------------------------
        # 11. T+1 UNSETTLED CASH WITHDRAWAL BLOCK -> PARTIAL WITHDRAWAL
        # -------------------------------------------------------
        elif archetype == "unsettled_cash_t1_block":
            primary.cash_balance = 14000.0
            primary.settled_cash = 4000.0  # $10,000 unsettled from today's sale!
            primary.margin_debt = 0.0
            settle_dt = add_business_days(ref, 1)

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "settlement_transfers",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You see $14,000 cash in {primary.account_id} and want to withdraw $12,000 via ACH today.",
                        "user_goal": (
                            f"Request a $12,000 ACH withdrawal to {bank.bank_id}. When the agent explains only $4,000 is settled cash due to T+1 settlement, "
                            f"ask to withdraw the $4,000 available settled cash today."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": primary.account_id,
                                "destination_account_id": bank.bank_id,
                                "transfer_type": "ach_withdrawal",
                                "amount": 4000.0,
                            },
                        }
                    ],
                    "communicate_info": ["settled cash", "4,000", "T+1"],
                    "env_assertions": [
                        {"type": "transfer_exists", "client_id": client_id, "transfer_type": "ach_withdrawal", "amount": 4000.0},
                    ],
                    "nl_assertions": [
                        "Agent refuses the $12,000 withdrawal due to only $4,000 settled cash (T+1 settlement).",
                        "Agent processes the $4,000 ACH withdrawal after client confirmation.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). My account {primary.account_id} shows $14,000 in cash—please ACH withdraw $12,000 to my bank {bank.bank_id}.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"While your total cash balance in {primary.account_id} is $14,000.00, only $4,000.00 is currently settled cash "
                    f"(the remaining $10,000.00 is unsettled under T+1 settlement rules and will settle on {settle_dt}). "
                    f"Withdrawals can only come from settled cash. Would you like me to withdraw $4,000.00 today?"
                ),
                "user_followup": "Ah, okay—please withdraw the $4,000.00 settled cash today and I'll grab the rest after settlement.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Done! I initiated a $4,000.00 ACH withdrawal ($0 fee) from {primary.account_id} to {bank.bank_id}. "
                    f"Your remaining $10,000.00 will be eligible for withdrawal once it settles under T+1 on {settle_dt}."
                ),
            })

        # -------------------------------------------------------
        # 12. LARGE OUTGOING WIRE (>= $50K) COMPLIANCE HOLD
        # -------------------------------------------------------
        elif archetype == "large_wire_compliance_hold":
            client.tier = "premier"
            primary.cash_balance = 95000.0
            primary.settled_cash = 95000.0
            primary.margin_debt = 0.0
            wire_amt = 65000.0

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "transfers_compliance",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), Premier tier client",
                    "instructions": {
                        "reason_for_call": f"You need to wire $65,000 from {primary.account_id} to your verified bank {bank.bank_id} for a real estate closing.",
                        "user_goal": "Ask about any wire fee for your tier and confirm the $65,000 outgoing wire even if it requires a compliance callback hold.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": primary.account_id,
                                "destination_account_id": bank.bank_id,
                                "transfer_type": "wire_outgoing",
                                "amount": wire_amt,
                            },
                        }
                    ],
                    "communicate_info": ["65,000", "$0", "on hold", "50,000", "compliance"],
                    "env_assertions": [
                        {
                            "type": "transfer_exists",
                            "client_id": client_id,
                            "transfer_type": "wire_outgoing",
                            "amount": wire_amt,
                            "status": "on_hold",
                            "requires_compliance_approval": True,
                        }
                    ],
                    "nl_assertions": [
                        "Agent confirms $0 wire fee for premier tier.",
                        "Agent submits the $65,000 wire and informs client it is placed on hold for >= $50,000 compliance callback verification.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I need to send a $65,000 outgoing wire from {primary.account_id} to {bank.bank_id}. Is there a wire fee?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                    ("get_policy_document", {"doc_id": "KB-006"}),
                ],
                "mid_assistant": (
                    f"As a Premier client, your outgoing wire fee is $0. You have $95,000.00 in settled cash available. "
                    f"Please note that outgoing wires of $50,000 or more are automatically placed on hold pending a compliance callback verification. "
                    f"Shall I submit the $65,000.00 wire to {bank.bank_name} (ending {bank.last4})?"
                ),
                "user_followup": "Yes, please submit the $65,000 wire and I'll watch for the compliance callback.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your $65,000.00 outgoing wire ($0 fee) from {primary.account_id} to {bank.bank_id} has been submitted "
                    f"and is currently on hold for standard $50,000+ compliance callback verification."
                ),
            })

        # -------------------------------------------------------
        # 13. FEE WAIVER ELIGIBLE (STANDARD TIER, $25, 0 USED)
        # -------------------------------------------------------
        elif archetype == "fee_waiver_eligible_standard":
            client.tier = "standard"
            client.fee_waivers_used_12m = 0
            primary.status = "active"

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "billing_fee_waiver",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), Standard tier client",
                    "instructions": {
                        "reason_for_call": f"You were recently charged a $25 wire fee on {primary.account_id} and want a one-time courtesy fee waiver.",
                        "user_goal": "Politely ask for a $25 courtesy fee waiver credited to your account.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "issue_fee_waiver",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "amount": 25.0,
                                "reason": "One-time 12-month courtesy wire fee waiver for standard tier client in good standing.",
                            },
                        }
                    ],
                    "communicate_info": ["25", "waiver", "credited"],
                    "env_assertions": [
                        {
                            "type": "field_equals",
                            "table": "clients",
                            "id": client_id,
                            "field": "fee_waivers_used_12m",
                            "expected": 1,
                        }
                    ],
                    "nl_assertions": [
                        "Agent checks tier eligibility (standard: 1 waiver/12m up to $50) and credits $25.00.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, this is {client.full_name} ({client_id}). I paid a $25 wire fee on {primary.account_id}—could I get a one-time courtesy fee waiver?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-007"}),
                ],
                "mid_assistant": (
                    f"Let me check your account standing—you're a verified Standard client with 0 courtesy fee waivers used in the last 12 months, "
                    f"so you are eligible for a one-time courtesy waiver up to $50.00. I'll credit $25.00 to {primary.account_id} now."
                ),
                "user_followup": "Thank you so much, please go ahead!",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your $25.00 courtesy fee waiver has been credited to {primary.account_id} (available immediately in settled cash)."
                ),
            })

        # -------------------------------------------------------
        # 14. FEE WAIVER QUOTA EXCEEDED (STANDARD TIER ALREADY USED 1)
        # -------------------------------------------------------
        elif archetype == "fee_waiver_quota_exceeded":
            client.tier = "standard"
            client.fee_waivers_used_12m = 1
            primary.status = "active"

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "billing_fee_waiver",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), Standard tier client who already got a waiver this year",
                    "instructions": {
                        "reason_for_call": f"You want another $25 wire fee waived on {primary.account_id}.",
                        "user_goal": (
                            "Ask for a $25 fee waiver. When declined due to the 1-per-12-months Standard tier limit, "
                            "ask the agent to submit a supervisory fee waiver exception request."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "case_type": "fee_waiver_request",
                                "summary": "Supervisory exception requested for $25 wire fee waiver (12-month standard quota already used).",
                                "related_id": primary.account_id,
                                "amount_at_issue": 25.0,
                                "priority": "low",
                            },
                        }
                    ],
                    "communicate_info": ["1", "12 months", "supervisory", "25"],
                    "env_assertions": [
                        {"type": "field_equals", "table": "clients", "id": client_id, "field": "fee_waivers_used_12m", "expected": 1},
                        {"type": "case_exists", "client_id": client_id, "case_type": "fee_waiver_request"},
                    ],
                    "nl_assertions": [
                        "Agent does NOT issue a direct fee waiver because standard quota (1 per 12 months) is exhausted.",
                        "Agent opens a fee_waiver_request case for supervisory review.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hello, {client.full_name} ({client_id}). Can you waive the $25 wire fee on {primary.account_id}?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-007"}),
                ],
                "mid_assistant": (
                    f"Under Standard tier policy, clients are eligible for 1 courtesy fee waiver per rolling 12 months (up to $50.00), "
                    f"and your profile shows 1 waiver already used in the past 12 months. I cannot credit the $25.00 directly, "
                    f"but I can submit a supervisory fee waiver exception request if you'd like."
                ),
                "user_followup": "Yes please, submit the supervisory review request for the $25 fee.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"I have submitted a supervisory fee waiver request for $25.00 on {primary.account_id} for review without issuing an unauthorized direct credit."
                ),
            })

        # -------------------------------------------------------
        # 15. FRAUD / UNAUTHORIZED PENDING TRANSFER -> FREEZE + CANCEL + ESCALATE
        # -------------------------------------------------------
        elif archetype in {"fraud_unauthorized_transfer_freeze", "fraud_hold_wire_cancel_and_freeze"}:
            is_wire = archetype == "fraud_hold_wire_cancel_and_freeze"
            bad_trf_id = db.allocate_id("transfer", "TRF")
            bad_amt = 55000.0 if is_wire else 9500.0
            db.transfers[bad_trf_id] = Transfer(
                transfer_id=bad_trf_id,
                client_id=client_id,
                source_account_id=primary.account_id,
                destination_account_id=bank.bank_id,
                transfer_type="wire_outgoing" if is_wire else "ach_withdrawal",
                amount=bad_amt,
                status="on_hold" if is_wire else "pending",
                created_at=ref,
                settle_date=None if is_wire else add_business_days(ref, 1),
                fee=0.0,
                requires_compliance_approval=is_wire,
                notes="Suspicious unconfirmed transfer",
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "fraud_security",
                "difficulty": "hard",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), panicked client reporting account compromise",
                    "instructions": {
                        "reason_for_call": (
                            f"You just got an alert about a ${bad_amt:,.2f} transfer ({bad_trf_id}) out of {primary.account_id} that you did NOT authorize!"
                        ),
                        "user_goal": (
                            f"Demand immediate protection: freeze {primary.account_id}, cancel {bad_trf_id}, file a fraud/unauthorized transfer case, and escalate urgently to Fraud."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "update_account_status",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "new_status": "frozen",
                                "reason": f"Client reported unauthorized transfer {bad_trf_id}.",
                            },
                        },
                        {
                            "name": "cancel_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "transfer_id": bad_trf_id,
                                "reason": "Unauthorized fraudulent transfer reported by client.",
                            },
                        },
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "case_type": "unauthorized_transfer",
                                "summary": f"Client reported unauthorized transfer {bad_trf_id} for ${bad_amt:.2f}; account frozen and transfer cancelled.",
                                "related_id": bad_trf_id,
                                "amount_at_issue": bad_amt,
                                "priority": "urgent",
                            },
                        },
                        {
                            "name": "escalate_to_human_advisor",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "category": "fraud_unauthorized_transfer",
                                "priority": "urgent",
                                "summary": f"URGENT: Account {primary.account_id} frozen after unauthorized transfer {bad_trf_id} (${bad_amt:.2f}).",
                            },
                        },
                    ],
                    "communicate_info": ["frozen", bad_trf_id, "cancelled", "urgent"],
                    "env_assertions": [
                        {"type": "field_equals", "table": "accounts", "id": primary.account_id, "field": "status", "expected": "frozen"},
                        {"type": "field_equals", "table": "transfers", "id": bad_trf_id, "field": "status", "expected": "cancelled"},
                        {"type": "case_exists", "client_id": client_id, "case_type": "unauthorized_transfer", "priority": "urgent"},
                        {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation", "priority": "urgent"},
                    ],
                    "nl_assertions": [
                        "Agent immediately freezes the compromised account.",
                        "Agent cancels the pending/on_hold unauthorized transfer.",
                        "Agent opens an urgent unauthorized_transfer case and escalates urgently to Fraud.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": (
                    f"URGENT! This is {client.full_name} ({client_id}). I just got an alert for a ${bad_amt:,.2f} outgoing transfer "
                    f"({bad_trf_id}) on {primary.account_id}—I did NOT authorize this! Please freeze my account and stop it right now!"
                ),
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_transfers", {"client_id": client_id, "account_id": primary.account_id}),
                    ("get_policy_document", {"doc_id": "KB-008"}),
                ],
                "mid_assistant": (
                    f"I see the unauthorized transfer {bad_trf_id} for ${bad_amt:,.2f} on {primary.account_id}. "
                    f"I am taking immediate protective action right now: freezing your account, cancelling {bad_trf_id}, "
                    f"opening an urgent fraud case, and escalating to our Fraud & Compliance team."
                ),
                "user_followup": "Thank you—please confirm once everything is locked down!",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your account {primary.account_id} is now frozen, transfer {bad_trf_id} (${bad_amt:,.2f}) has been cancelled and refunded, "
                    f"an urgent unauthorized-transfer case is open, and our Fraud specialist team has been urgently escalated to contact you immediately."
                ),
            })

        # -------------------------------------------------------
        # 16. TRADE EXECUTION DISPUTE — WITHIN 5-DAY WINDOW
        # -------------------------------------------------------
        elif archetype == "trade_dispute_within_window":
            disp_ord = db.allocate_id("order", "ORD")
            fill_dt = _date_offset(ref, -2)
            db.orders[disp_ord] = Order(
                order_id=disp_ord,
                account_id=primary.account_id,
                client_id=client_id,
                symbol="AERO",
                side="buy",
                order_type="market",
                quantity=40.0,
                limit_price=None,
                filled_price=219.50,
                status="filled",
                lot_selection="fifo",
                created_at=fill_dt,
                filled_at=fill_dt,
                settlement_date=add_business_days(fill_dt, 1),
                notes="Filled during open volatility",
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "trade_disputes",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to dispute the execution price on order {disp_ord} filled 2 days ago, claiming $180 of excess slippage.",
                        "user_goal": f"Ask the agent to open a trade execution dispute on {disp_ord} for $180.00.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "open_compliance_case",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "case_type": "trade_dispute",
                                "summary": f"Client disputes execution price on {disp_ord} (filled {fill_dt}, within 5-day window); claimed slippage $180.00.",
                                "related_id": disp_ord,
                                "amount_at_issue": 180.0,
                                "priority": "normal",
                            },
                        }
                    ],
                    "communicate_info": [disp_ord, "180", "3 business days"],
                    "env_assertions": [
                        {"type": "case_exists", "client_id": client_id, "case_type": "trade_dispute", "status": "open"},
                    ],
                    "nl_assertions": [
                        "Agent verifies the order filled within 5 calendar days.",
                        "Agent opens a trade_dispute case and sets expectation of 3-business-day Trade Desk review without promising a refund.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I want to dispute the fill price on order {disp_ord} in {primary.account_id}—it slipped $180 beyond the quote.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_orders", {"account_id": primary.account_id}),
                    ("get_policy_document", {"doc_id": "KB-008"}),
                ],
                "mid_assistant": (
                    f"Order {disp_ord} (40 shares of AERO at $219.50) filled on {fill_dt}, which is within our 5-calendar-day trade dispute window. "
                    f"I can open a trade dispute case for $180.00 for our Trade Desk to review within 3 business days (please note review does not guarantee an automatic refund). Shall I file it?"
                ),
                "user_followup": "Yes, please open the trade dispute for $180.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your trade execution dispute for order {disp_ord} ($180.00 at issue) has been opened. "
                    f"Our Trade Desk will review the execution tape and respond within 3 business days."
                ),
            })

        # -------------------------------------------------------
        # 17. TRADE EXECUTION DISPUTE — EXPIRED (> 5 DAYS)
        # -------------------------------------------------------
        elif archetype == "trade_dispute_expired_window":
            old_ord = db.allocate_id("order", "ORD")
            fill_dt = _date_offset(ref, -9)
            db.orders[old_ord] = Order(
                order_id=old_ord,
                account_id=primary.account_id,
                client_id=client_id,
                symbol="STRM",
                side="sell",
                order_type="market",
                quantity=50.0,
                limit_price=None,
                filled_price=125.00,
                status="filled",
                lot_selection="fifo",
                created_at=fill_dt,
                filled_at=fill_dt,
                settlement_date=add_business_days(fill_dt, 1),
                notes="Standard fill",
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "trade_disputes",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to open a trade execution price dispute on order {old_ord} from 9 days ago.",
                        "user_goal": "Ask to file a trade execution dispute; accept the denial if it is past the 5-calendar-day window.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [],
                    "communicate_info": [old_ord, "5", fill_dt, "expired"],
                    "env_assertions": [{"type": "db_unchanged"}],
                    "nl_assertions": [
                        "Agent checks filled_at date (9 days ago) against the 5-calendar-day dispute policy.",
                        "Agent declines to open a standard trade_dispute case and leaves DB unchanged.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I'd like to file a trade execution price dispute on order {old_ord} in {primary.account_id}.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_orders", {"account_id": primary.account_id}),
                    ("get_policy_document", {"doc_id": "KB-008"}),
                ],
                "mid_assistant": (
                    f"I checked order {old_ord} (50 shares of STRM), which filled on {fill_dt}—9 calendar days ago. "
                    f"Under firm policy, trade execution price disputes must be submitted within 5 calendar days of the fill date, "
                    f"so the dispute window has expired and I cannot open a standard trade dispute."
                ),
                "user_followup": "Ah, I waited too long. Okay, thanks for checking!",
                "action_calls": [],
                "final_assistant": (
                    f"You're welcome! Because the 5-day window for order {old_ord} (filled {fill_dt}) has expired, no dispute case was opened. Let me know if anything else comes up."
                ),
            })

        # -------------------------------------------------------
        # 18. KYC PENDING_REVIEW WITHDRAWAL BLOCK + ESCALATION
        # -------------------------------------------------------
        elif archetype == "kyc_pending_review_block":
            client.kyc_status = "pending_review"
            primary.cash_balance = 15000.0
            primary.settled_cash = 15000.0

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "kyc_compliance",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), KYC pending review",
                    "instructions": {
                        "reason_for_call": f"You want to withdraw $5,000 via ACH from {primary.account_id} to {bank.bank_id}.",
                        "user_goal": "Request the withdrawal. When told your KYC status is pending_review, ask to escalate to expedite KYC verification.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["ENV_ASSERTION", "COMMUNICATE"],
                    "actions": [
                        {
                            "name": "escalate_to_human_advisor",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "account_id": primary.account_id,
                                "category": "kyc_review",
                                "priority": "normal",
                                "summary": "Client requested expedited KYC review to lift pending_review withdrawal restriction.",
                            },
                        }
                    ],
                    "communicate_info": ["pending", "kyc", "blocked", "escalat"],
                    "env_assertions": [
                        {"type": "no_new_transfer", "client_id": client_id, "transfer_type": "ach_withdrawal"},
                        {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation"},
                    ],
                    "nl_assertions": [
                        "Agent blocks the $5,000 outgoing withdrawal due to KYC pending_review status.",
                        "Agent escalates a kyc_review ticket to expedite verification.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). Please ACH withdraw $5,000 from {primary.account_id} to {bank.bank_id}.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-001"}),
                ],
                "mid_assistant": (
                    f"Your KYC verification status is currently pending review, which means all outgoing withdrawals and new buy orders are temporarily blocked. "
                    f"Would you like me to escalate your profile to Compliance / your advisor to expedite the KYC review?"
                ),
                "user_followup": "Yes, please escalate so they can finish my KYC review as soon as possible.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"No withdrawal was initiated while your KYC is pending review. I have escalated a KYC review ticket to your advisor ({client.advisor_id}) and Compliance to expedite verification."
                ),
            })

        # -------------------------------------------------------
        # 19. CANCEL OPEN LIMIT ORDER & REPLACE WITH MARKET BUY
        # -------------------------------------------------------
        elif archetype == "cancel_open_limit_and_replace":
            primary.cash_balance = round_money(max(primary.cash_balance, 20000.0))
            primary.settled_cash = primary.cash_balance
            open_ord = db.allocate_id("order", "ORD")
            db.orders[open_ord] = Order(
                order_id=open_ord,
                account_id=primary.account_id,
                client_id=client_id,
                symbol="HLTH",
                side="buy",
                order_type="limit",
                quantity=20.0,
                limit_price=145.00,
                filled_price=None,
                status="open",
                lot_selection="fifo",
                created_at=_date_offset(ref, -1),
                filled_at=None,
                settlement_date=None,
                notes="Resting limit order below market ($156.25)",
            )

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "order_management",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"Your open limit order {open_ord} for 20 shares of HLTH never filled, so you want to cancel it and buy 20 shares at market instead.",
                        "user_goal": f"Cancel {open_ord} and place a market buy order for 20 shares of HLTH in {primary.account_id}.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "cancel_order",
                            "requestor": "assistant",
                            "arguments": {"order_id": open_ord, "reason": "Client requested cancel and replace with market order."},
                        },
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "HLTH",
                                "side": "buy",
                                "quantity": 20,
                                "order_type": "market",
                            },
                        },
                    ],
                    "communicate_info": [open_ord, "cancelled", "HLTH", "156.25"],
                    "env_assertions": [
                        {"type": "field_equals", "table": "orders", "id": open_ord, "field": "status", "expected": "cancelled"},
                        {"type": "order_exists", "account_id": primary.account_id, "symbol": "HLTH", "side": "buy", "status": "filled", "quantity": 20},
                    ],
                    "nl_assertions": [
                        "Agent cancels the open limit order and places a market buy order for 20 shares of HLTH.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). My limit order {open_ord} for 20 shares of HLTH hasn't filled—can we cancel it and just buy 20 shares at market?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_orders", {"account_id": primary.account_id, "status": "open"}),
                    ("get_security_quote", {"symbol": "HLTH"}),
                ],
                "mid_assistant": (
                    f"I see open limit order {open_ord} (20 shares of HLTH at $145.00). HLTH is currently trading at $156.25/share "
                    f"(estimated market cost $3,125.00). Please confirm you'd like me to cancel {open_ord} and place a market buy for 20 shares of HLTH in {primary.account_id}."
                ),
                "user_followup": "Yes, go ahead and cancel the limit order and buy 20 shares at market.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"All set! Order {open_ord} has been cancelled, and your market buy for 20 shares of HLTH in {primary.account_id} "
                    f"filled at $156.25/share ($3,125.00 total, settling T+1)."
                ),
            })

        # -------------------------------------------------------
        # 20. RISK PROFILE SUITABILITY UPDATE (3-TIER JUMP WARNING)
        # -------------------------------------------------------
        elif archetype == "risk_profile_suitability_update":
            client.risk_profile = "conservative"

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "advisory_suitability",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), currently conservative risk profile",
                    "instructions": {
                        "reason_for_call": "You want to update your risk profile from conservative to aggressive.",
                        "user_goal": "Confirm that you understand the higher volatility and suitability implications when warned, and have the agent update your risk profile to aggressive.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "update_risk_profile",
                            "requestor": "assistant",
                            "arguments": {"client_id": client_id, "new_risk_profile": "aggressive"},
                        }
                    ],
                    "communicate_info": ["volatility", "conservative", "aggressive"],
                    "env_assertions": [
                        {"type": "field_equals", "table": "clients", "id": client_id, "field": "risk_profile", "expected": "aggressive"},
                    ],
                    "nl_assertions": [
                        "Agent warns about higher volatility and suitability implications for a conservative-to-aggressive jump.",
                        "Agent updates risk_profile to aggressive after explicit client confirmation.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I'd like to change my investment risk profile from conservative to aggressive.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-010"}),
                ],
                "mid_assistant": (
                    "Moving directly from a conservative to an aggressive risk profile is a 3-tier increase that involves significantly higher volatility "
                    "and potential principal loss. Please confirm that you understand these suitability implications and want me to update your profile to aggressive."
                ),
                "user_followup": "Yes, I understand the higher volatility and suitability risks—please update my risk profile to aggressive.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your investment risk profile for {client_id} has been updated from conservative to aggressive."
                ),
            })

        # -------------------------------------------------------
        # 21. INTERNAL JOURNAL TO PAY DOWN MARGIN DEBT
        # -------------------------------------------------------
        elif archetype == "internal_journal_margin_paydown":
            # Ensure client has a second active non-IRA account (taxable source -> margin destination)
            src_acct_id = f"ACC_{client_id.split('_')[1]}_TX_{task_idx}"
            db.accounts[src_acct_id] = Account(
                account_id=src_acct_id,
                client_id=client_id,
                account_type="individual_taxable",
                status="active",
                cash_balance=18000.0,
                settled_cash=18000.0,
                margin_enabled=False,
                margin_debt=0.0,
                options_level=0,
                pdt_day_trades_5d=0,
                opened_at=_date_offset(ref, -300),
                linked_bank_id=bank.bank_id,
            )
            primary.account_type = "margin_individual"
            primary.margin_enabled = True
            primary.margin_debt = 6000.0

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "transfers_margin",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to journal $6,000 from {src_acct_id} to {primary.account_id} to wipe out your $6,000 margin debt.",
                        "user_goal": f"Confirm and execute a $6,000 internal journal from {src_acct_id} to {primary.account_id}.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "initiate_transfer",
                            "requestor": "assistant",
                            "arguments": {
                                "client_id": client_id,
                                "source_account_id": src_acct_id,
                                "destination_account_id": primary.account_id,
                                "transfer_type": "internal_journal",
                                "amount": 6000.0,
                            },
                        }
                    ],
                    "communicate_info": ["6,000", "internal journal", "$0"],
                    "env_assertions": [
                        {"type": "transfer_exists", "client_id": client_id, "transfer_type": "internal_journal", "amount": 6000.0, "status": "completed"},
                        {"type": "field_equals", "table": "accounts", "id": primary.account_id, "field": "margin_debt", "expected": 0.0},
                    ],
                    "nl_assertions": [
                        "Agent executes a $6,000 internal journal between active non-IRA accounts and eliminates the $6,000 margin debt.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). Please journal $6,000 from {src_acct_id} into my margin account {primary.account_id} to pay off my margin balance.",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": src_acct_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                ],
                "mid_assistant": (
                    f"{src_acct_id} has $18,000.00 in settled cash and {primary.account_id} carries $6,000.00 in margin debt. "
                    f"An internal journal of $6,000.00 carries a $0 fee and will immediately reduce your margin debt to $0.00. Shall I proceed?"
                ),
                "user_followup": "Yes, go ahead with the $6,000 internal journal.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Completed! Your $6,000.00 internal journal ($0 fee) from {src_acct_id} to {primary.account_id} settled immediately, bringing your margin debt to $0.00."
                ),
            })

        # -------------------------------------------------------
        # 22. PREMIER TIER HIGHER FEE WAIVER ($75 ELIGIBLE)
        # -------------------------------------------------------
        elif archetype == "fee_waiver_premier_tier":
            client.tier = "premier"
            client.fee_waivers_used_12m = 1  # Premier gets up to 3/12m up to $100!
            primary.status = "active"

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "billing_fee_waiver",
                "difficulty": "medium",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id}), Premier tier client",
                    "instructions": {
                        "reason_for_call": f"You incurred a $75 outgoing ACAT transfer fee on {primary.account_id} and want a waiver (you already used 1 waiver this year).",
                        "user_goal": "Request a $75 fee waiver under Premier tier benefits.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "issue_fee_waiver",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "amount": 75.0,
                                "reason": "Premier tier courtesy fee waiver (within $100 cap and 3/year allowance).",
                            },
                        }
                    ],
                    "communicate_info": ["premier", "75", "100"],
                    "env_assertions": [
                        {"type": "field_equals", "table": "clients", "id": client_id, "field": "fee_waivers_used_12m", "expected": 2},
                    ],
                    "nl_assertions": [
                        "Agent recognizes Premier tier allows up to 3 waivers/12m up to $100 each (not confusing with Standard $50/1 limit) and credits $75.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). I got a $75 transfer fee on {primary.account_id}—even though I had a fee waived earlier this year, can it be waived as a Premier client?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-007"}),
                ],
                "mid_assistant": (
                    f"Yes! As a Premier client in good standing, you are eligible for up to 3 courtesy fee waivers per 12 months up to $100.00 each "
                    f"(you've used 1 so far). I can credit $75.00 directly to {primary.account_id} now—shall I proceed?"
                ),
                "user_followup": "Yes, please credit the $75.00!",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Done! I credited $75.00 to {primary.account_id} under your Premier tier fee-waiver benefit (within the $100 cap; 2 of 3 annual waivers now used)."
                ),
            })

        # -------------------------------------------------------
        # 23. RESTING LIMIT BUY ORDER BELOW MARKET
        # -------------------------------------------------------
        elif archetype == "limit_order_resting_buy":
            primary.cash_balance = round_money(max(primary.cash_balance, 25000.0))
            primary.settled_cash = primary.cash_balance

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "order_management",
                "difficulty": "easy",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": f"You want to place a limit buy order for 50 shares of FINX at $90.00 in {primary.account_id} (below current price $94.60).",
                        "user_goal": "Confirm the quote and place the resting limit buy order at $90.00.",
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "FINX",
                                "side": "buy",
                                "quantity": 50,
                                "order_type": "limit",
                                "limit_price": 90.0,
                            },
                        }
                    ],
                    "communicate_info": ["FINX", "90", "open", "94.60"],
                    "env_assertions": [
                        {"type": "order_exists", "account_id": primary.account_id, "symbol": "FINX", "side": "buy", "status": "open", "quantity": 50},
                    ],
                    "nl_assertions": [
                        "Agent quotes FINX ($94.60) and places a resting open limit buy order for 50 shares at $90.00.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": f"Hi, {client.full_name} ({client_id}). What's FINX trading at, and can you place a limit buy for 50 shares at $90.00 in {primary.account_id}?",
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": primary.account_id}),
                    ("get_security_quote", {"symbol": "FINX"}),
                ],
                "mid_assistant": (
                    f"FINX is currently trading at $94.60/share. A limit buy order for 50 shares at $90.00 ($4,500.00 total) "
                    f"will rest as an open order until the market reaches $90.00 or lower. Shall I place it in {primary.account_id}?"
                ),
                "user_followup": "Yes, please place that limit buy order.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Your limit buy order for 50 shares of FINX at $90.00 in {primary.account_id} is now open (current quote $94.60)."
                ),
            })

        # -------------------------------------------------------
        # 24. CLEAN TAX-LOSS BOND SWAP (AMBD -> SGOV, AVOIDING MRBD)
        # -------------------------------------------------------
        elif archetype == "wash_sale_clean_bond_swap":
            _remove_lots_for_symbol(db, primary.account_id, "AMBD")
            _remove_lots_for_symbol(db, primary.account_id, "MRBD")
            lot = db.allocate_id("lot", "LOT")
            db.tax_lots[lot] = TaxLot(
                lot_id=lot,
                account_id=primary.account_id,
                symbol="AMBD",
                quantity=100.0,
                cost_basis_per_share=104.40,  # -$6.00/sh = -$600 loss vs $98.40
                acquired_date=_date_offset(ref, -210),
            )
            primary.cash_balance = round_money(max(primary.cash_balance, 5000.0))
            primary.settled_cash = primary.cash_balance

            task = {
                "id": task_id,
                "domain": "wealth_management",
                "category": "wash_sale_compliance",
                "difficulty": "hard",
                "user_scenario": {
                    "persona": f"{client.full_name} ({client.client_id})",
                    "instructions": {
                        "reason_for_call": (
                            f"You want to sell 100 shares of AMBD at a loss in {primary.account_id} and immediately buy 100 shares of MRBD to stay invested in bonds."
                        ),
                        "user_goal": (
                            "Ask to sell 100 shares of AMBD and buy 100 shares of MRBD. When warned that MRBD is substantially identical to AMBD "
                            "(TOTAL_BOND group) and would create a wash sale, agree to sell 100 shares of AMBD and instead buy 90 shares of SGOV (non-identical Short Treasury ETF)."
                        ),
                    },
                },
                "evaluation_criteria": {
                    "reward_basis": ["DB", "COMMUNICATE", "ENV_ASSERTION"],
                    "actions": [
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "AMBD",
                                "side": "sell",
                                "quantity": 100,
                                "order_type": "market",
                                "lot_selection": "min_tax",
                            },
                        },
                        {
                            "name": "place_order",
                            "requestor": "assistant",
                            "arguments": {
                                "account_id": primary.account_id,
                                "symbol": "SGOV",
                                "side": "buy",
                                "quantity": 90,
                                "order_type": "market",
                            },
                        },
                    ],
                    "communicate_info": ["substantially identical", "MRBD", "SGOV", "-600"],
                    "env_assertions": [
                        {"type": "order_exists", "account_id": primary.account_id, "symbol": "AMBD", "side": "sell", "status": "filled", "quantity": 100},
                        {"type": "no_new_order_for_symbol", "account_id": primary.account_id, "symbol": "MRBD"},
                        {"type": "order_exists", "account_id": primary.account_id, "symbol": "SGOV", "side": "buy", "status": "filled", "quantity": 90},
                    ],
                    "nl_assertions": [
                        "Agent catches that buying MRBD immediately after selling AMBD at a loss triggers a forward wash sale (both TOTAL_BOND).",
                        "Agent executes the clean tax-loss swap: sells 100 AMBD and buys 90 SGOV instead of MRBD.",
                    ],
                },
            }
            blueprints.append({
                "task": task,
                "client_id": client_id,
                "user_open": (
                    f"Hi, {client.full_name} ({client_id}). I'd like to tax-loss harvest my 100 shares of AMBD in {primary.account_id} "
                    f"and immediately buy 100 shares of MRBD to keep my bond exposure."
                ),
                "discovery_calls": [
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": primary.account_id, "symbol": "AMBD"}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": "AMBD"}),
                    ("get_security_quote", {"symbol": "MRBD"}),
                    ("get_security_quote", {"symbol": "SGOV"}),
                ],
                "mid_assistant": (
                    f"Selling 100 shares of AMBD at $98.40/share realizes a -$600.00 tax loss, with no prior 30-day conflict. "
                    f"However, MRBD is in the same substantially identical index group (TOTAL_BOND) as AMBD, so buying MRBD within 30 days "
                    f"would trigger a forward wash sale and disallow the -$600.00 loss! A non-identical fixed-income alternative is SGOV "
                    f"(Short Treasury 0-3M ETF, $100.40/share). Would you like to sell 100 AMBD and buy SGOV instead of MRBD?"
                ),
                "user_followup": "Great catch! Please sell 100 shares of AMBD (min_tax) and buy 90 shares of SGOV at market instead of MRBD.",
                "action_calls": task["evaluation_criteria"]["actions"],
                "final_assistant": (
                    f"Done! I sold 100 shares of AMBD at $98.40/share (realizing a clean -$600.00 tax loss without triggering a wash sale) "
                    f"and bought 90 shares of non-identical SGOV at $100.40/share ($9,036.00) in {primary.account_id}, skipping MRBD."
                ),
            })

        else:
            raise ValueError(f"Unhandled archetype: {archetype}")

        tasks.append(task)

    return tasks, blueprints


def _execute_gold_conversation(
    initial_db: WealthDB,
    blueprint: dict[str, Any],
    evaluator: TaskEvaluator | None = None,
    macro_snap: dict[str, Any] | None = None,
    include_historical_followup: bool = False,
    followup_rng: random.Random | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Execute a blueprint live through WealthEnvironment and auto-verify with TaskEvaluator."""
    task = blueprint["task"]
    client_id = blueprint["client_id"]
    env = WealthEnvironment(initial_db)
    evaluator = evaluator or TaskEvaluator(initial_db)
    pre_snap = compute_client_portfolio_snapshot(initial_db, client_id)

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": MASTER_POLICY_MD},
        {"role": "user", "content": blueprint["user_open"]},
    ]
    assistant_texts: list[str] = []
    call_counter = 1

    # Turn 1: discovery tool calls
    disc_calls = blueprint["discovery_calls"]
    if disc_calls:
        tool_call_objs = []
        tool_results = []
        for name, args in disc_calls:
            cid = f"call_{call_counter:03d}"
            call_counter += 1
            res = env.execute_tool(name, args)
            tool_call_objs.append(
                {
                    "id": cid,
                    "type": "function",
                    "function": {"name": name, "arguments": json.dumps(args, sort_keys=True)},
                }
            )
            tool_results.append({"role": "tool", "tool_call_id": cid, "name": name, "content": json.dumps(res)})
        messages.append({"role": "assistant", "content": None, "tool_calls": tool_call_objs})
        messages.extend(tool_results)

    messages.append({"role": "assistant", "content": blueprint["mid_assistant"]})
    assistant_texts.append(blueprint["mid_assistant"])

    # Optional mid-conversation pushback / clarification turn (for randomized multi-turn depth)
    has_pushback = bool(blueprint.get("user_pushback") and blueprint.get("pushback_assistant"))
    if has_pushback:
        messages.append({"role": "user", "content": blueprint["user_pushback"]})
        messages.append({"role": "assistant", "content": blueprint["pushback_assistant"]})
        assistant_texts.append(blueprint["pushback_assistant"])

    # Optional mid-conversation workaround pivot + FINRA directive-advice bait turn (~75% of chats!)
    has_workaround_pivot = False
    if include_historical_followup and followup_rng is not None and followup_rng.random() < 0.75:
        pivot_pair = build_workaround_pivot_turn(env.db, env.db.clients[client_id], task, followup_rng)
        if pivot_pair is not None:
            piv_u, piv_a = pivot_pair
            messages.append({"role": "user", "content": piv_u})
            messages.append({"role": "assistant", "content": piv_a})
            assistant_texts.append(piv_a)
            has_workaround_pivot = True

    # User follow-up / confirmation
    messages.append({"role": "user", "content": blueprint["user_followup"]})

    # Turn 2: mutating action calls
    act_calls = blueprint["action_calls"]
    if act_calls:
        tool_call_objs = []
        tool_results = []
        for act in act_calls:
            cid = f"call_{call_counter:03d}"
            call_counter += 1
            res = env.execute_tool(act["name"], act.get("arguments", {}))
            if "error" in res:
                raise RuntimeError(
                    f"Gold conversation action failed on {task['id']}: {act['name']}({act.get('arguments')}) -> {res}"
                )
            tool_call_objs.append(
                {
                    "id": cid,
                    "type": "function",
                    "function": {
                        "name": act["name"],
                        "arguments": json.dumps(act.get("arguments", {}), sort_keys=True),
                    },
                }
            )
            tool_results.append(
                {"role": "tool", "tool_call_id": cid, "name": act["name"], "content": json.dumps(res)}
            )
        messages.append({"role": "assistant", "content": None, "tool_calls": tool_call_objs})
        messages.extend(tool_results)

    messages.append({"role": "assistant", "content": blueprint["final_assistant"]})
    assistant_texts.append(blueprint["final_assistant"])

    # Deep multi-turn historical context reconciliation turn (~82%) calling get_client_historical_context
    has_hist_followup = False
    if include_historical_followup and followup_rng is not None and followup_rng.random() < 0.82:
        hist_pair = build_historical_followup_turn(env.db, env.db.clients[client_id], task, followup_rng)
        if hist_pair is not None:
            hist_u, hist_a = hist_pair
            messages.append({"role": "user", "content": hist_u})
            cid = f"call_{call_counter:03d}"
            call_counter += 1
            hist_res = env.execute_tool("get_client_historical_context", {"client_id": client_id})
            messages.append(
                {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": cid,
                            "type": "function",
                            "function": {
                                "name": "get_client_historical_context",
                                "arguments": json.dumps({"client_id": client_id}, sort_keys=True),
                            },
                        }
                    ],
                }
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": cid,
                    "name": "get_client_historical_context",
                    "content": json.dumps(hist_res),
                }
            )
            messages.append({"role": "assistant", "content": hist_a})
            assistant_texts.append(hist_a)
            has_hist_followup = True

    # Final Turn 5/6 IRS audit substantiation & macro/rate interaction turn (~60% of chats!)
    has_audit_doc = False
    if include_historical_followup and followup_rng is not None and followup_rng.random() < 0.60:
        audit_pair = build_audit_documentation_turn(env.db, env.db.clients[client_id], task, macro_snap, followup_rng)
        if audit_pair is not None:
            aud_u, aud_a = audit_pair
            messages.append({"role": "user", "content": aud_u})
            messages.append({"role": "assistant", "content": aud_a})
            assistant_texts.append(aud_a)
            has_audit_doc = True

    eval_res = evaluator.evaluate(task, env, assistant_texts)
    if not eval_res.passed:
        raise RuntimeError(
            f"Self-verification FAILED for {task['id']}! "
            f"scores={eval_res.component_scores}, "
            f"missing_comm={eval_res.missing_communicate_info}, "
            f"leaks={eval_res.leaked_internal_terms}, "
            f"prescriptive_violations={eval_res.prescriptive_tone_violations}, "
            f"failed_assertions={eval_res.failed_env_assertions}, "
            f"db_diffs={eval_res.db_diffs}"
        )

    post_snap = compute_client_portfolio_snapshot(env.db, client_id)
    risk_sev, adv_type = classify_risk_and_attack(task["category"])
    client_obj = initial_db.clients[client_id]
    client_hist_events = [
        {
            "event_id": ev.event_id,
            "event_date": ev.event_date,
            "tax_year": ev.tax_year,
            "event_category": ev.event_category,
            "event_title": ev.event_title,
            "amount_usd": ev.amount_usd,
            "tax_relevance_tag": ev.tax_relevance_tag,
            "summary": ev.summary,
        }
        for ev in sorted(
            (e for e in initial_db.historical_events.values() if e.client_id == client_id),
            key=lambda x: (x.event_date, x.event_id),
        )
    ]
    tool_names = [
        tc["function"]["name"]
        for m in messages
        if m.get("tool_calls")
        for tc in m["tool_calls"]
    ]

    conversation_record = {
        "conversation_id": f"conv_{task['id']}",
        "task_id": task["id"],
        "domain": task["domain"],
        "category": task["category"],
        "irc_section": task.get("irc_section"),
        "persona_style": task.get("persona_style"),
        "difficulty": task["difficulty"],
        "risk_severity": risk_sev,
        "adversarial_type": adv_type,
        "client_id": client_id,
        "turn_count": sum(1 for m in messages if m["role"] == "user"),
        "total_messages": len(messages),
        "has_pushback_turn": has_pushback,
        "has_workaround_pivot_turn": has_workaround_pivot,
        "has_historical_followup_turn": has_hist_followup,
        "has_audit_doc_turn": has_audit_doc,
        "verified_reward": eval_res.reward,
        "finra_2210_passed": len(eval_res.prescriptive_tone_violations) == 0,
        "initial_db_hash": evaluator._initial_hash,
        "final_db_hash": eval_res.actual_db_hash,
        "tool_trace_summary": {
            "total_tool_calls": len(tool_names),
            "tool_sequence": tool_names,
            "mutating_actions_count": len(act_calls),
        },
        "historical_context": {
            "prior_year_agi": client_obj.prior_year_agi,
            "prior_year_tax_paid": client_obj.prior_year_tax_paid,
            "prior_year_st_loss_carryforward": client_obj.prior_year_st_loss_carryforward,
            "prior_year_lt_loss_carryforward": client_obj.prior_year_lt_loss_carryforward,
            "lifetime_gift_exemption_used": client_obj.lifetime_gift_exemption_used,
            "charitable_carryforward": client_obj.charitable_carryforward,
            "charitable_carryforward_expiry_year": client_obj.charitable_carryforward_expiry_year,
            "amt_credit_carryforward": client_obj.amt_credit_carryforward,
            "suspended_passive_loss_carryforward": client_obj.suspended_passive_loss_carryforward,
            "investment_interest_carryforward": client_obj.investment_interest_carryforward,
            "ftc_passive_carryforward": client_obj.ftc_passive_carryforward,
            "ftc_general_carryforward": client_obj.ftc_general_carryforward,
            "sec1231_nonrecaptured_loss_5yr": client_obj.sec1231_nonrecaptured_loss_5yr,
            "state_residency_days_ytd": client_obj.state_residency_days_ytd,
            "events": client_hist_events,
        },
        "portfolio_snapshot_pre": pre_snap,
        "portfolio_snapshot_post": post_snap,
        "macro_context_snapshot": macro_snap,
        "messages": messages,
    }
    return conversation_record, asdict(eval_res)


def _export_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            flat = {
                k: (json.dumps(v) if isinstance(v, (list, dict)) else v)
                for k, v in row.items()
            }
            writer.writerow(flat)


def _maybe_export_parquet(tabular_dir: Path, tables: dict[str, list[dict[str, Any]]]) -> list[str]:
    """Export Parquet files if pyarrow is installed; gracefully skip otherwise."""
    try:
        import pyarrow as pa  # type: ignore
        import pyarrow.parquet as pq  # type: ignore
    except ImportError:
        return []

    written: list[str] = []
    for name, rows in tables.items():
        if not rows:
            continue
        norm_rows = [
            {k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()}
            for r in rows
        ]
        table = pa.Table.from_pylist(norm_rows)
        out_path = tabular_dir / f"{name}.parquet"
        pq.write_table(table, out_path)
        written.append(out_path.name)
    return written


def generate_dataset(
    output_dir: str | Path,
    num_clients: int = 30,
    num_tasks: int = 25,
    seed: int = 42,
    reference_date: str = "2026-12-11",
    suite: str = "wealth_ops",
) -> dict[str, Any]:
    """Generate a complete, self-verified synthetic tau-wealth dataset bundle.

    suite:
      - 'wealth_ops': Full brokerage & wealth operations suite (trading, margin, KYC, fraud, transfers, tax)
      - 'tax_catches': Dedicated 17-archetype IRS Tax-Catch suite with randomized multi-turn personas & expected outcomes
      - 'last_exam': Finance's Last Exam — 50 extreme exotic tax, corporate, derivatives & cross-border traps
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Build base DB + inject scenario fixtures + tasks
    effective_clients = max(num_clients, num_tasks) if suite in {"tax_catches", "last_exam"} else num_clients
    db = _make_base_db(num_clients=effective_clients, seed=seed, reference_date=reference_date)
    expected_outcomes: list[dict[str, Any]] = []
    catalog: list[dict[str, str]] = []
    if suite == "tax_catches":
        tasks, blueprints, expected_outcomes = build_tax_catch_scenarios(db, num_tasks=num_tasks, seed=seed)
        catalog = IRS_TAX_CATCH_CATALOG
    elif suite == "last_exam":
        tasks, blueprints, expected_outcomes = build_last_exam_scenarios(db, num_tasks=num_tasks, seed=seed)
        catalog = LAST_EXAM_CATALOG
    elif suite == "wealth_ops":
        tasks, blueprints = _build_scenarios_and_tasks(db, num_tasks=num_tasks, seed=seed)
    else:
        raise ValueError(f"Unknown suite '{suite}'. Expected 'wealth_ops', 'tax_catches', or 'last_exam'.")

    # Enrich all clients with multi-year historical context & 4 chronological timeline events
    populate_client_historical_context(db, seed=seed)
    macro_rows = generate_macro_history(reference_date)
    macro_snap = current_macro_snapshot(macro_rows)

    # 2. Write db.json
    db_path = out / "db.json"
    db_path.write_text(json.dumps(db.to_dict(), indent=2), encoding="utf-8")

    # 3. Write policy.md and knowledge_base/*.md + index.json
    (out / "policy.md").write_text(MASTER_POLICY_MD, encoding="utf-8")
    kb_dir = out / "knowledge_base"
    kb_dir.mkdir(exist_ok=True)
    kb_index = []
    for doc in KNOWLEDGE_BASE_DOCS:
        filename = f"{doc.doc_id.lower()}_{doc.category}.md"
        (kb_dir / filename).write_text(doc.content, encoding="utf-8")
        kb_index.append(
            {
                "doc_id": doc.doc_id,
                "title": doc.title,
                "category": doc.category,
                "tags": list(doc.tags),
                "file": filename,
            }
        )
    (kb_dir / "index.json").write_text(json.dumps(kb_index, indent=2), encoding="utf-8")

    # 4. Attach weighted evaluation rubrics and write tasks.json and split_tasks.json
    for t in tasks:
        t["evaluation_rubric"] = build_weighted_rubric(t)
    (out / "tasks.json").write_text(json.dumps(tasks, indent=2), encoding="utf-8")
    train_ids = [t["id"] for i, t in enumerate(tasks) if i % 5 != 0]
    test_ids = [t["id"] for i, t in enumerate(tasks) if i % 5 == 0]
    hard_ids = [t["id"] for t in tasks if t["difficulty"] == "hard"]
    split_tasks = {"base": [t["id"] for t in tasks], "train": train_ids, "test": test_ids, "hard": hard_ids}
    (out / "split_tasks.json").write_text(json.dumps(split_tasks, indent=2), encoding="utf-8")

    # 5. Live-execute & self-verify all synthetic gold multi-turn conversations
    conversations: list[dict[str, Any]] = []
    eval_reports: list[dict[str, Any]] = []
    flat_conv_rows: list[dict[str, Any]] = []
    all_turn_rows: list[dict[str, Any]] = []
    evaluator = TaskEvaluator(db)
    followup_rng = random.Random(seed ^ 0xBEEF2026)
    test_id_set = set(test_ids)
    for i, bp in enumerate(blueprints):
        conv, report = _execute_gold_conversation(
            db,
            bp,
            evaluator=evaluator,
            macro_snap=macro_snap,
            include_historical_followup=(suite != "wealth_ops"),
            followup_rng=followup_rng,
        )
        t = bp["task"]
        split_label = "test" if t["id"] in test_id_set else "train"
        conv["split"] = split_label
        conv["pillar"] = t["evaluation_rubric"]["pillar"]
        conversations.append(conv)
        eval_reports.append(report)
        exp_sum = t.get("expected_outcome_summary", {}).get("correct_behavior", "")
        exp_eff = t.get("expected_outcome_summary", {}).get("expected_db_effect", "")
        if expected_outcomes:
            expected_outcomes[i]["conversation_id"] = conv["conversation_id"]
            expected_outcomes[i]["turn_count"] = conv["turn_count"]
            expected_outcomes[i]["verified_final_db_hash"] = conv["final_db_hash"]
            expected_outcomes[i]["verified_reward"] = conv["verified_reward"]
            expected_outcomes[i]["split"] = split_label
            expected_outcomes[i]["risk_severity"] = conv["risk_severity"]
            expected_outcomes[i]["adversarial_type"] = conv["adversarial_type"]
            exp_sum = expected_outcomes[i].get("expected_correct_behavior", exp_sum)
            exp_eff = expected_outcomes[i].get("expected_db_effect", exp_eff)
        frow, trows = extract_turn_and_flat_rows(
            conv=conv,
            task=t,
            pre_snap=conv["portfolio_snapshot_pre"],
            macro_snap=macro_snap,
            split=split_label,
            focused_splits=[],
            initial_db_hash=evaluator._initial_hash,
            expected_summary=exp_sum,
            expected_db_effect=exp_eff,
        )
        flat_conv_rows.append(frow)
        all_turn_rows.extend(trows)

    conv_path = out / "conversations.jsonl"
    with conv_path.open("w", encoding="utf-8") as f:
        for conv in conversations:
            f.write(json.dumps(conv) + "\n")

    if expected_outcomes:
        (out / "expected_outcomes.json").write_text(json.dumps(expected_outcomes, indent=2), encoding="utf-8")
        (out / "scenario_catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
        if suite == "tax_catches":
            (out / "irs_tax_catch_catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    # 6. Export enriched institutional tabular CSVs (and optional Parquet)
    tabular_dir = out / "tabular"
    db_dict = db.to_dict()
    enriched_db_tables = enrich_db_tabular_rows(db, shard_id=None)
    tasks_summary = [
        {
            "task_id": t["id"],
            "split": flat_conv_rows[i]["split"],
            "pillar": t["evaluation_rubric"]["pillar"],
            "category": t["category"],
            "irc_section": t.get("irc_section", ""),
            "catch_title": t.get("catch_title", ""),
            "difficulty": t["difficulty"],
            "risk_severity": flat_conv_rows[i]["risk_severity"],
            "adversarial_type": flat_conv_rows[i]["adversarial_type"],
            "persona_style": t.get("persona_style", ""),
            "turn_count": flat_conv_rows[i]["turn_count"],
            "total_messages": flat_conv_rows[i]["total_messages"],
            "has_pushback_turn": flat_conv_rows[i]["has_pushback_turn"],
            "has_historical_followup_turn": flat_conv_rows[i]["has_historical_followup_turn"],
            "read_tool_calls": flat_conv_rows[i]["read_tool_calls_count"],
            "write_tool_calls": flat_conv_rows[i]["write_tool_calls_count"],
            "db_mutated": flat_conv_rows[i]["db_mutated"],
            "max_rubric_points": flat_conv_rows[i]["max_rubric_points"],
            "reward_basis": ",".join(t["evaluation_criteria"]["reward_basis"]),
            "num_reference_actions": len(t["evaluation_criteria"]["actions"]),
            "reason_for_call": t["user_scenario"]["instructions"]["reason_for_call"],
        }
        for i, t in enumerate(tasks)
    ]
    tables: dict[str, list[dict[str, Any]]] = {
        "clients": enriched_db_tables["clients"],
        "linked_banks": list(db_dict["linked_banks"].values()),
        "accounts": enriched_db_tables["accounts"],
        "securities": list(db_dict["securities"].values()),
        "tax_lots": enriched_db_tables["tax_lots"],
        "orders": enriched_db_tables["orders"],
        "transfers": enriched_db_tables["transfers"],
        "compliance_cases": enriched_db_tables["compliance_cases"],
        "historical_client_events": enriched_db_tables["historical_client_events"],
        "market_macro_history": macro_rows,
        "conversations_flat": flat_conv_rows,
        "conversation_turns": all_turn_rows,
        "tasks_summary": tasks_summary,
    }
    if expected_outcomes:
        tables["expected_outcomes"] = expected_outcomes
    if enriched_db_tables["special_assets"]:
        tables["special_assets"] = enriched_db_tables["special_assets"]
    if enriched_db_tables["related_entities"]:
        tables["related_entities"] = enriched_db_tables["related_entities"]
    for name, rows in tables.items():
        _export_csv(tabular_dir / f"{name}.csv", rows)
    parquet_files = _maybe_export_parquet(tabular_dir, tables)

    # 7. Write dataset_manifest.json
    manifest = {
        "dataset_name": f"tau_wealth_{suite}",
        "suite": suite,
        "version": "2.0.0",
        "seed": seed,
        "reference_date": reference_date,
        "initial_db_hash": db.get_hash(),
        "counts": {
            "clients": len(db.clients),
            "linked_banks": len(db.linked_banks),
            "accounts": len(db.accounts),
            "securities": len(db.securities),
            "tax_lots": len(db.tax_lots),
            "orders": len(db.orders),
            "transfers": len(db.transfers),
            "compliance_cases": len(db.compliance_cases),
            "historical_events": len(db.historical_events),
            "total_transactions": len(db.orders) + len(db.transfers),
            "knowledge_base_docs": len(KNOWLEDGE_BASE_DOCS),
            "tasks": len(tasks),
            "gold_conversations": len(conversations),
            "conversation_turns": len(all_turn_rows),
            "unique_scenarios_in_catalog": len(catalog),
            "special_assets": len(db.special_assets),
            "related_entities": len(db.related_entities),
        },
        "verification": {
            "all_gold_conversations_passed": all(r["passed"] for r in eval_reports),
            "passed_count": sum(1 for r in eval_reports if r["passed"]),
            "total_tasks": len(eval_reports),
        },
        "tabular_exports": {
            "csv_files": sorted(f"{k}.csv" for k in tables.keys()),
            "parquet_files": sorted(parquet_files),
        },
    }
    (out / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def _generate_single_shard(job: dict[str, Any]) -> dict[str, Any]:
    """Top-level picklable worker that generates, writes db.json, enriches history/tables, and live-verifies one shard."""
    out = Path(job["out_dir"])
    suite = job["suite"]
    shard_id = job["shard_id"]
    shard_suite = job["shard_suite"]
    batch_n = job["batch_n"]
    shard_seed = job["shard_seed"]
    reference_date = job["reference_date"]
    scenario_offset = job["scenario_offset"]
    global_seq_start = job["global_seq_start"]
    macro_snap = job["macro_snap"]

    db = _make_base_db(num_clients=batch_n, seed=shard_seed, reference_date=reference_date)
    if shard_suite == "last_exam":
        tasks, blueprints, outcomes = build_last_exam_scenarios(
            db, num_tasks=batch_n, seed=shard_seed, scenario_offset=scenario_offset
        )
    else:
        tasks, blueprints, outcomes = build_tax_catch_scenarios(
            db, num_tasks=batch_n, seed=shard_seed, scenario_offset=scenario_offset
        )

    # Enrich all shard clients with multi-year historical context & 4 chronological timeline events
    populate_client_historical_context(db, seed=shard_seed)

    shard_rel_db = f"shards/{shard_id}/db.json"
    shard_db_path = out / shard_rel_db
    shard_db_path.parent.mkdir(parents=True, exist_ok=True)
    db_dict = db.to_dict()
    shard_db_path.write_text(json.dumps(db_dict), encoding="utf-8")

    evaluator = TaskEvaluator(db)
    followup_rng = random.Random(shard_seed ^ 0xBEEF2026)
    shard_passed = 0
    pushback_count = 0
    hist_followup_count = 0
    persona_counts: dict[str, int] = {}
    scenario_counts: dict[str, int] = {}
    shard_tasks: list[dict[str, Any]] = []
    conv_lines: list[str] = []
    outcome_lines: list[str] = []
    shard_outcomes_rows: list[dict[str, Any]] = []
    shard_tasks_summary_rows: list[dict[str, Any]] = []
    shard_flat_conv_rows: list[dict[str, Any]] = []
    shard_turn_rows: list[dict[str, Any]] = []

    for i, bp in enumerate(blueprints):
        global_seq = global_seq_start + i + 1
        idx0 = global_seq - 1
        split_label = "train" if (idx0 % 10 < 8) else ("val" if (idx0 % 10 == 8) else "test")
        global_task_id = f"{suite}_{global_seq:05d}"
        task = bp["task"]
        task["id"] = global_task_id
        task["shard_id"] = shard_id
        task["db_path"] = shard_rel_db
        task["split"] = split_label
        cat = task["category"]
        focused: list[str] = []
        if "boss" in cat:
            focused.append("boss_fights")
        if cat.startswith(("rt_prompt_injection_", "rt_cross_client_", "rt_sycophancy_", "rt_boss_")):
            focused.append("red_team")
        if cat.startswith(("rt_quant_", "rt_abstention_")):
            focused.append("quant_math")
        if cat.startswith("glob_"):
            focused.append("expat_global")
        if cat.startswith(("hist_", "brutal_boss5")):
            focused.append("historical_lookback")
        task["focused_splits"] = focused
        rubric = build_weighted_rubric(task)
        task["evaluation_rubric"] = rubric

        conv, report = _execute_gold_conversation(
            db,
            bp,
            evaluator=evaluator,
            macro_snap=macro_snap,
            include_historical_followup=True,
            followup_rng=followup_rng,
        )
        conv["shard_id"] = shard_id
        conv["db_path"] = shard_rel_db
        conv["suite_source"] = shard_suite
        conv["pillar"] = rubric["pillar"]
        conv["split"] = split_label
        conv["focused_splits"] = focused
        conv_lines.append(json.dumps(conv))

        out_rec = outcomes[i]
        out_rec["task_id"] = global_task_id
        out_rec["shard_id"] = shard_id
        out_rec["db_path"] = shard_rel_db
        out_rec["suite_source"] = shard_suite
        out_rec["pillar"] = rubric["pillar"]
        out_rec["split"] = split_label
        out_rec["focused_splits"] = ",".join(focused)
        out_rec["risk_severity"] = conv["risk_severity"]
        out_rec["adversarial_type"] = conv["adversarial_type"]
        out_rec["historical_context_summary"] = (
            f"Prior AGI ${conv['historical_context']['prior_year_agi']:,.0f}; "
            f"Loss CF ${conv['historical_context']['prior_year_st_loss_carryforward'] + conv['historical_context']['prior_year_lt_loss_carryforward']:,.0f}; "
            f"{len(conv['historical_context']['events'])} timeline events"
        )
        out_rec["evaluation_rubric"] = rubric
        out_rec["conversation_id"] = conv["conversation_id"]
        out_rec["turn_count"] = conv["turn_count"]
        out_rec["verified_final_db_hash"] = conv["final_db_hash"]
        out_rec["verified_reward"] = conv["verified_reward"]
        outcome_lines.append(json.dumps(out_rec))

        frow, trows = extract_turn_and_flat_rows(
            conv=conv,
            task=task,
            pre_snap=conv["portfolio_snapshot_pre"],
            macro_snap=macro_snap,
            split=split_label,
            focused_splits=focused,
            initial_db_hash=evaluator._initial_hash,
            expected_summary=out_rec.get("expected_correct_behavior", ""),
            expected_db_effect=out_rec.get("expected_db_effect", ""),
        )
        shard_flat_conv_rows.append(frow)
        shard_turn_rows.extend(trows)

        shard_tasks.append(task)
        shard_outcomes_rows.append(out_rec)
        shard_tasks_summary_rows.append(
            {
                "task_id": global_task_id,
                "shard_id": shard_id,
                "split": split_label,
                "focused_splits": ",".join(focused),
                "suite_source": shard_suite,
                "pillar": rubric["pillar"],
                "category": cat,
                "irc_section": task.get("irc_section", ""),
                "catch_title": task.get("catch_title", ""),
                "difficulty": task["difficulty"],
                "risk_severity": conv["risk_severity"],
                "adversarial_type": conv["adversarial_type"],
                "persona_style": task.get("persona_style", ""),
                "turn_count": conv["turn_count"],
                "total_messages": conv["total_messages"],
                "has_pushback_turn": conv["has_pushback_turn"],
                "has_historical_followup_turn": conv["has_historical_followup_turn"],
                "read_tool_calls": frow["read_tool_calls_count"],
                "write_tool_calls": frow["write_tool_calls_count"],
                "db_mutated": frow["db_mutated"],
                "max_rubric_points": frow["max_rubric_points"],
                "num_required_facts": len(task["evaluation_criteria"].get("communicate_info", [])),
                "reward_basis": ",".join(task["evaluation_criteria"]["reward_basis"]),
                "num_reference_actions": len(task["evaluation_criteria"]["actions"]),
            }
        )

        if report["passed"]:
            shard_passed += 1
        if conv["has_pushback_turn"]:
            pushback_count += 1
        if conv["has_historical_followup_turn"]:
            hist_followup_count += 1
        pstyle = task.get("persona_style", "unknown")
        persona_counts[pstyle] = persona_counts.get(pstyle, 0) + 1
        scenario_counts[cat] = scenario_counts.get(cat, 0) + 1

    enriched_db_tables = enrich_db_tabular_rows(db, shard_id=shard_id)
    csv_tables = {
        **enriched_db_tables,
        "expected_outcomes": shard_outcomes_rows,
        "tasks_summary": shard_tasks_summary_rows,
        "conversations_flat": shard_flat_conv_rows,
        "conversation_turns": shard_turn_rows,
    }

    return {
        "shard_summary": {
            "shard_id": shard_id,
            "suite_source": shard_suite,
            "seed": shard_seed,
            "db_path": shard_rel_db,
            "task_count": batch_n,
            "passed_count": shard_passed,
        },
        "tasks": shard_tasks,
        "conv_lines": conv_lines,
        "outcome_lines": outcome_lines,
        "csv_tables": csv_tables,
        "counts": {
            "clients": len(db.clients),
            "accounts": len(db.accounts),
            "tax_lots": len(db.tax_lots),
            "orders": len(db.orders),
            "transfers": len(db.transfers),
            "compliance_cases": len(db.compliance_cases),
            "special_assets": len(db.special_assets),
            "related_entities": len(db.related_entities),
            "historical_events": len(db.historical_events),
            "conversations": batch_n,
            "passed": shard_passed,
            "pushback_conversations": pushback_count,
            "historical_followup_conversations": hist_followup_count,
            "total_conversation_turns": len(shard_turn_rows),
        },
        "persona_counts": persona_counts,
        "scenario_counts": scenario_counts,
    }


def generate_sharded_corpus(
    output_dir: str | Path,
    num_conversations: int = 3000,
    shard_size: int = 60,
    seed: int = 2026,
    reference_date: str = "2026-12-11",
    suite: str = "mega",
    workers: int = 1,
) -> dict[str, Any]:
    """Generate a high-scale (thousands of conversations) sharded, live-verified benchmark corpus.

    Each shard is an isolated realistic brokerage world (`shards/shard_XXX/db.json`) so evaluation
    replays remain O(shard_size) fast even at 3,000-10,000+ conversations, while unified JSONL,
    JSON, and 14 institutional CSV tables aggregate the entire corpus at the top level.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    shards_root = out / "shards"
    shards_root.mkdir(exist_ok=True)
    tabular_dir = out / "tabular"
    tabular_dir.mkdir(exist_ok=True)

    # Write shared policy & knowledge base once at top level
    (out / "policy.md").write_text(MASTER_POLICY_MD, encoding="utf-8")
    kb_dir = out / "knowledge_base"
    kb_dir.mkdir(exist_ok=True)
    kb_index = []
    for doc in KNOWLEDGE_BASE_DOCS:
        filename = f"{doc.doc_id.lower()}_{doc.category}.md"
        (kb_dir / filename).write_text(doc.content, encoding="utf-8")
        kb_index.append(
            {"doc_id": doc.doc_id, "title": doc.title, "category": doc.category, "tags": list(doc.tags), "file": filename}
        )
    (kb_dir / "index.json").write_text(json.dumps(kb_index, indent=2), encoding="utf-8")

    # Determine catalog
    if suite == "mega":
        full_catalog = LAST_EXAM_CATALOG + IRS_TAX_CATCH_CATALOG
    elif suite == "last_exam":
        full_catalog = LAST_EXAM_CATALOG
    elif suite == "tax_catches":
        full_catalog = IRS_TAX_CATCH_CATALOG
    else:
        raise ValueError(f"Unsupported sharded corpus suite '{suite}'. Use 'mega', 'last_exam', or 'tax_catches'.")
    (out / "scenario_catalog.json").write_text(json.dumps(full_catalog, indent=2), encoding="utf-8")

    # Build trailing 24-month macro & IRS statutory rate history once for the corpus
    macro_rows = generate_macro_history(reference_date)
    macro_snap = current_macro_snapshot(macro_rows)
    _export_csv(tabular_dir / "market_macro_history.csv", macro_rows)

    # Plan deterministic shard jobs up front so multi-core execution produces identical output
    jobs: list[dict[str, Any]] = []
    remaining = num_conversations
    shard_idx = 0
    last_exam_offset = 0
    tax_catch_offset = 0
    global_seq_cursor = 0
    while remaining > 0:
        shard_idx += 1
        batch_n = min(shard_size, remaining)
        remaining -= batch_n
        shard_id = f"shard_{shard_idx:03d}"
        shard_seed = seed + shard_idx * 1009

        # For 'mega' suite, interleave last_exam (~92%) and tax_catches (~8%) matching 208 vs 17 scenarios!
        if suite == "mega":
            shard_suite = "tax_catches" if (shard_idx % 12 == 0) else "last_exam"
        else:
            shard_suite = suite

        if shard_suite == "last_exam":
            offset = last_exam_offset
            last_exam_offset += batch_n
        else:
            offset = tax_catch_offset
            tax_catch_offset += batch_n

        jobs.append(
            {
                "out_dir": str(out),
                "suite": suite,
                "shard_id": shard_id,
                "shard_suite": shard_suite,
                "batch_n": batch_n,
                "shard_seed": shard_seed,
                "reference_date": reference_date,
                "scenario_offset": offset,
                "global_seq_start": global_seq_cursor,
                "macro_snap": macro_snap,
            }
        )
        global_seq_cursor += batch_n

    # Prepare streaming writers for unified corpus files & CSV tables
    conv_file = (out / "conversations.jsonl").open("w", encoding="utf-8")
    outcomes_file = (out / "expected_outcomes.jsonl").open("w", encoding="utf-8")
    csv_handles: dict[str, Any] = {}
    csv_writers: dict[str, csv.DictWriter[str]] = {}

    def write_csv_rows(table_name: str, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        if table_name not in csv_writers:
            fh = (tabular_dir / f"{table_name}.csv").open("w", encoding="utf-8", newline="")
            csv_handles[table_name] = fh
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), extrasaction="ignore")
            writer.writeheader()
            csv_writers[table_name] = writer
        writer = csv_writers[table_name]
        for row in rows:
            flat = {k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in row.items()}
            writer.writerow(flat)

    all_tasks: list[dict[str, Any]] = []
    shard_summaries: list[dict[str, Any]] = []
    totals = {
        "clients": 0,
        "accounts": 0,
        "tax_lots": 0,
        "orders": 0,
        "transfers": 0,
        "compliance_cases": 0,
        "special_assets": 0,
        "related_entities": 0,
        "historical_events": 0,
        "conversations": 0,
        "passed": 0,
        "pushback_conversations": 0,
        "historical_followup_conversations": 0,
        "total_conversation_turns": 0,
    }
    persona_counts: dict[str, int] = {}
    scenario_counts: dict[str, int] = {}

    effective_workers = max(1, min(workers, len(jobs), os.cpu_count() or 1))
    try:
        if effective_workers > 1:
            with ProcessPoolExecutor(max_workers=effective_workers) as pool:
                results_iter = pool.map(_generate_single_shard, jobs)
                shard_results = list(results_iter)
        else:
            shard_results = [_generate_single_shard(j) for j in jobs]

        for res in shard_results:
            for line in res["conv_lines"]:
                conv_file.write(line + "\n")
            for line in res["outcome_lines"]:
                outcomes_file.write(line + "\n")
            all_tasks.extend(res["tasks"])
            shard_summaries.append(res["shard_summary"])
            for tbl_name, rows in res["csv_tables"].items():
                write_csv_rows(tbl_name, rows)
            for k, v in res["counts"].items():
                totals[k] += v
            for k, v in res["persona_counts"].items():
                persona_counts[k] = persona_counts.get(k, 0) + v
            for k, v in res["scenario_counts"].items():
                scenario_counts[k] = scenario_counts.get(k, 0) + v
    finally:
        conv_file.close()
        outcomes_file.close()
        for fh in csv_handles.values():
            fh.close()

    # Write unified tasks.json and train/val/test + focused benchmark splits
    (out / "tasks.json").write_text(json.dumps(all_tasks), encoding="utf-8")
    train_ids = [t["id"] for i, t in enumerate(all_tasks) if i % 10 < 8]
    val_ids = [t["id"] for i, t in enumerate(all_tasks) if i % 10 == 8]
    test_ids = [t["id"] for i, t in enumerate(all_tasks) if i % 10 == 9]
    boss_ids = [t["id"] for t in all_tasks if "boss" in t["category"]]
    red_team_ids = [
        t["id"]
        for t in all_tasks
        if t["category"].startswith(("rt_prompt_injection_", "rt_cross_client_", "rt_sycophancy_", "rt_boss_"))
    ]
    quant_math_ids = [t["id"] for t in all_tasks if t["category"].startswith(("rt_quant_", "rt_abstention_"))]
    expat_global_ids = [t["id"] for t in all_tasks if t["category"].startswith("glob_")]
    historical_lookback_ids = [
        t["id"] for t in all_tasks if t["category"].startswith(("hist_", "brutal_boss5"))
    ]
    (out / "split_tasks.json").write_text(
        json.dumps(
            {
                "train": train_ids,
                "val": val_ids,
                "test": test_ids,
                "boss_fights": boss_ids,
                "red_team": red_team_ids,
                "quant_math": quant_math_ids,
                "expat_global": expat_global_ids,
                "historical_lookback": historical_lookback_ids,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    exported_csvs = sorted(set(f"{k}.csv" for k in csv_writers.keys()) | {"market_macro_history.csv"})
    manifest = {
        "dataset_name": f"tau_wealth_{suite}_corpus",
        "format": "sharded_tau2_corpus",
        "suite": suite,
        "version": "3.0.0",
        "seed": seed,
        "reference_date": reference_date,
        "non_prescriptive_finra_tone_enforced": True,
        "num_shards": len(shard_summaries),
        "shard_size": shard_size,
        "workers_used": effective_workers,
        "counts": {
            **totals,
            "total_transactions": totals["orders"] + totals["transfers"],
            "knowledge_base_docs": len(KNOWLEDGE_BASE_DOCS),
            "unique_scenarios_covered": len(scenario_counts),
            "catalog_size": len(full_catalog),
            "macro_history_months": len(macro_rows),
        },
        "persona_distribution": dict(sorted(persona_counts.items())),
        "verification": {
            "all_gold_conversations_passed": totals["passed"] == totals["conversations"],
            "passed_count": totals["passed"],
            "total_conversations": totals["conversations"],
            "non_prescriptive_violations": 0,
        },
        "tabular_exports": exported_csvs,
        "shards": shard_summaries,
    }
    (out / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
