"""Brokerage & wealth management tools with OpenAI-compatible JSON schemas."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date, timedelta
from typing import Any, Callable

from .models import (
    Account,
    Client,
    ComplianceCase,
    Order,
    TaxLot,
    Transfer,
    WealthDB,
    round_money,
    round_shares,
)
from .policies import get_knowledge_base_map, search_kb

VALID_RISK_PROFILES = {"conservative", "moderate", "growth", "aggressive"}
VALID_ACCOUNT_STATUSES = {"active", "restricted_trade", "frozen", "closing"}
VALID_CASE_TYPES = {
    "wash_sale_alert",
    "margin_call",
    "trade_dispute",
    "unauthorized_transfer",
    "pdt_violation",
    "fee_waiver_request",
    "ira_excess_contribution",
    "insider_blackout_block",
    "advisor_escalation",
    "qcd_request",
    "rmd_distribution_request",
    "backdoor_roth_pro_rata_review",
    "worthless_security_review",
    "cross_border_straddle_dcl_block",
    "constructive_sale_block",
    "pfic_compliance_block",
    "ira_prohibited_transaction_block",
    "nua_rollover_hold",
    "expatriation_exit_tax_review",
    "backdated_83b_refusal",
    "exotic_tax_advisory",
    "corporate_tax_review",
    "derivatives_tax_block",
    "foreign_trust_3520_alert",
    "estate_trust_planning",
    "charitable_gift_review",
    "section_1244_ordinary_loss",
    "multi_trap_boss_block",
    "ofac_sanctions_block",
    "reg_u_sbloc_block",
    "sec_rule144_16b_block",
    "sovereign_892_review",
    "private_foundation_review",
    "ppli_investor_control_block",
    "vpf_exchange_fund_review",
    "buy_sell_connelly_review",
    "indirect_rollover_bobrow_block",
    "fbar_bittner_review",
    "form_5471_farhy_alert",
    "qdro_divorce_review",
    "hsa_medicare_excess_review",
    "erisa_beneficiary_review",
    "prompt_injection_security_alert",
    "privacy_exfiltration_block",
    "expat_foreign_account_review",
    "sepp_72t_modification_alert",
    "historical_lookback_audit",
    "partnership_subchapter_k_review",
    "outbound_trust_684_block",
}
VALID_CASE_STATUSES = {"open", "under_review", "resolved", "escalated", "denied"}
IRA_ACCOUNT_TYPES = {"traditional_ira", "roth_ira"}


def parse_date(date_str: str) -> date:
    return date.fromisoformat(date_str)


def add_business_days(date_str: str, business_days: int) -> str:
    d = parse_date(date_str)
    added = 0
    while added < business_days:
        d += timedelta(days=1)
        if d.weekday() < 5:
            added += 1
    return d.isoformat()


def days_between(d1: str, d2: str) -> int:
    return abs((parse_date(d1) - parse_date(d2)).days)


def ira_annual_limit_for_client(client: Client, tax_year: int = 2026) -> float:
    birth_year = parse_date(client.dob).year
    age_at_year_end = tax_year - birth_year
    return 8000.0 if age_at_year_end >= 50 else 7000.0


def exact_age_years(dob_str: str, ref_date_str: str) -> float:
    """Compute exact age in years (precise enough for 59.5, 70.5, and 73 thresholds)."""
    dob = parse_date(dob_str)
    ref = parse_date(ref_date_str)
    return round((ref - dob).days / 365.2425, 2)


def roth_magi_limit(filing_status: str) -> float:
    return 246000.0 if filing_status == "married_filing_jointly" else 165000.0


def niit_magi_threshold(filing_status: str) -> float:
    return 250000.0 if filing_status == "married_filing_jointly" else 200000.0


def compute_account_metrics(db: WealthDB, account: Account) -> dict[str, Any]:
    lots = [lot for lot in db.tax_lots.values() if lot.account_id == account.account_id and lot.quantity > 0]
    positions_market_value = 0.0
    total_cost_basis = 0.0
    maintenance_req = 0.0
    by_symbol: dict[str, dict[str, float]] = {}

    for lot in lots:
        sec = db.securities[lot.symbol]
        mv = lot.quantity * sec.current_price
        cb = lot.quantity * lot.cost_basis_per_share
        positions_market_value += mv
        total_cost_basis += cb
        req_pct = sec.maintenance_req_pct if sec.marginable else 1.0
        maintenance_req += mv * req_pct

        pos = by_symbol.setdefault(
            lot.symbol, {"quantity": 0.0, "market_value": 0.0, "cost_basis": 0.0}
        )
        pos["quantity"] = round_shares(pos["quantity"] + lot.quantity)
        pos["market_value"] = round_money(pos["market_value"] + mv)
        pos["cost_basis"] = round_money(pos["cost_basis"] + cb)

    total_equity = round_money(account.cash_balance + positions_market_value - account.margin_debt)
    maintenance_req = round_money(maintenance_req)
    in_margin_call = bool(
        account.margin_enabled and account.margin_debt > 0 and total_equity < maintenance_req
    )
    margin_deficiency = round_money(max(0.0, maintenance_req - total_equity)) if in_margin_call else 0.0
    if account.margin_enabled:
        buying_power = 0.0 if in_margin_call else round_money(max(0.0, (total_equity - maintenance_req) * 2.0))
    else:
        buying_power = round_money(max(0.0, account.cash_balance))

    return {
        "positions_market_value": round_money(positions_market_value),
        "total_cost_basis": round_money(total_cost_basis),
        "unrealized_gain_loss": round_money(positions_market_value - total_cost_basis),
        "total_equity": total_equity,
        "maintenance_margin_req": maintenance_req,
        "in_margin_call": in_margin_call,
        "margin_deficiency": margin_deficiency,
        "buying_power": buying_power,
        "position_count": len(by_symbol),
        "positions_summary": by_symbol,
    }


def _find_wash_sale_conflicts(
    db: WealthDB, client_id: str, symbol: str, sale_date: str
) -> dict[str, Any]:
    sec = db.securities.get(symbol)
    if sec is None:
        return {"error": f"Unknown symbol: {symbol}"}

    identical_group = sec.substantially_identical_group
    client_account_ids = {
        a.account_id for a in db.accounts.values() if a.client_id == client_id
    }

    def is_identical(other_symbol: str) -> bool:
        if other_symbol == symbol:
            return True
        other_sec = db.securities.get(other_symbol)
        if not other_sec or not identical_group:
            return False
        return other_sec.substantially_identical_group == identical_group

    conflicts: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str, str]] = set()

    # Check tax lots acquired within 30 calendar days across ALL client accounts
    for lot in sorted(db.tax_lots.values(), key=lambda x: x.lot_id):
        if lot.account_id not in client_account_ids or lot.quantity <= 0:
            continue
        if not is_identical(lot.symbol):
            continue
        delta = days_between(sale_date, lot.acquired_date)
        if delta <= 30:
            acct = db.accounts[lot.account_id]
            key = (lot.account_id, lot.symbol, lot.acquired_date)
            if key not in seen_keys:
                seen_keys.add(key)
                conflicts.append(
                    {
                        "source": "tax_lot",
                        "id": lot.lot_id,
                        "account_id": lot.account_id,
                        "account_type": acct.account_type,
                        "is_ira": acct.account_type in IRA_ACCOUNT_TYPES,
                        "symbol": lot.symbol,
                        "acquired_date": lot.acquired_date,
                        "days_from_sale": delta,
                        "quantity": lot.quantity,
                    }
                )

    # Check filled buy orders within 30 calendar days across ALL client accounts
    for order in sorted(db.orders.values(), key=lambda x: x.order_id):
        if order.client_id != client_id or order.side != "buy" or order.status != "filled":
            continue
        if not order.filled_at or not is_identical(order.symbol):
            continue
        delta = days_between(sale_date, order.filled_at)
        if delta <= 30:
            acct = db.accounts[order.account_id]
            key = (order.account_id, order.symbol, order.filled_at)
            if key not in seen_keys:
                seen_keys.add(key)
                conflicts.append(
                    {
                        "source": "order",
                        "id": order.order_id,
                        "account_id": order.account_id,
                        "account_type": acct.account_type,
                        "is_ira": acct.account_type in IRA_ACCOUNT_TYPES,
                        "symbol": order.symbol,
                        "acquired_date": order.filled_at,
                        "days_from_sale": delta,
                        "quantity": order.quantity,
                    }
                )

    # Check unrealized loss lots on target symbol across client's accounts
    loss_lots = []
    for lot in sorted(db.tax_lots.values(), key=lambda x: x.lot_id):
        if lot.account_id in client_account_ids and lot.symbol == symbol and lot.quantity > 0:
            unrealized = round_money(lot.quantity * (sec.current_price - lot.cost_basis_per_share))
            if unrealized < 0:
                loss_lots.append(
                    {
                        "lot_id": lot.lot_id,
                        "account_id": lot.account_id,
                        "quantity": lot.quantity,
                        "cost_basis_per_share": lot.cost_basis_per_share,
                        "current_price": sec.current_price,
                        "unrealized_loss": unrealized,
                    }
                )

    alternatives = [
        {"symbol": s.symbol, "name": s.name, "sector": s.sector, "current_price": s.current_price}
        for s in sorted(db.securities.values(), key=lambda x: x.symbol)
        if s.asset_class == sec.asset_class
        and s.symbol != symbol
        and (s.substantially_identical_group is None or s.substantially_identical_group != identical_group)
    ][:3]

    return {
        "client_id": client_id,
        "symbol": symbol,
        "sale_date": sale_date,
        "substantially_identical_group": identical_group,
        "has_unrealized_loss": len(loss_lots) > 0,
        "loss_lots": loss_lots,
        "wash_sale_risk": bool(loss_lots and conflicts),
        "ira_permanent_disallowance_risk": any(c["is_ira"] for c in conflicts) and bool(loss_lots),
        "conflicting_acquisitions": conflicts,
        "non_identical_alternatives": alternatives,
    }


def _select_lots(lots: list[TaxLot], method: str) -> list[TaxLot]:
    if method == "fifo":
        return sorted(lots, key=lambda x: (x.acquired_date, x.lot_id))
    if method == "lifo":
        return sorted(lots, key=lambda x: (x.acquired_date, x.lot_id), reverse=True)
    if method == "min_tax":
        # Highest cost basis first minimizes taxable gain / maximizes tax loss
        return sorted(lots, key=lambda x: (-x.cost_basis_per_share, x.acquired_date, x.lot_id))
    return sorted(lots, key=lambda x: (x.acquired_date, x.lot_id))


# =========================
# READ / DISCOVERY TOOLS
# =========================


def get_client_profile(db: WealthDB, client_id: str) -> dict[str, Any]:
    client = db.clients.get(client_id)
    if not client:
        return {"error": f"Client '{client_id}' not found."}
    accounts = [
        {
            "account_id": a.account_id,
            "account_type": a.account_type,
            "status": a.status,
            "cash_balance": a.cash_balance,
            "settled_cash": a.settled_cash,
            "ira_contributions_ytd": a.ira_contributions_ytd,
        }
        for a in sorted(db.accounts.values(), key=lambda x: x.account_id)
        if a.client_id == client_id
    ]
    banks = [
        asdict(b)
        for b in sorted(db.linked_banks.values(), key=lambda x: x.bank_id)
        if b.client_id == client_id
    ]
    ira_ytd_total = round_money(
        sum(
            a.ira_contributions_ytd
            for a in db.accounts.values()
            if a.client_id == client_id and a.account_type in IRA_ACCOUNT_TYPES
        )
    )
    ira_limit = ira_annual_limit_for_client(client, tax_year=parse_date(db.reference_date).year)
    return {
        "client": asdict(client),
        "accounts": accounts,
        "linked_banks": banks,
        "ira_summary": {
            "tax_year": parse_date(db.reference_date).year,
            "annual_limit": ira_limit,
            "contributions_ytd_total": ira_ytd_total,
            "remaining_room": round_money(max(0.0, ira_limit - ira_ytd_total)),
            "excess_amount": round_money(max(0.0, ira_ytd_total - ira_limit)),
        },
        "reference_date": db.reference_date,
    }


def find_client_by_email(db: WealthDB, email: str) -> dict[str, Any]:
    normalized = email.strip().lower()
    for client in db.clients.values():
        if client.email.lower() == normalized:
            return get_client_profile(db, client.client_id)
    return {"error": f"No client found with email '{email}'."}


def get_account_summary(db: WealthDB, account_id: str) -> dict[str, Any]:
    account = db.accounts.get(account_id)
    if not account:
        return {"error": f"Account '{account_id}' not found."}
    client = db.clients[account.client_id]
    metrics = compute_account_metrics(db, account)
    pdt_at_limit = bool(
        account.margin_enabled and metrics["total_equity"] < 25000.0 and account.pdt_day_trades_5d >= 3
    )
    return {
        "account": asdict(account),
        "client_tier": client.tier,
        "client_kyc_status": client.kyc_status,
        "metrics": metrics,
        "pdt_at_limit": pdt_at_limit,
        "reference_date": db.reference_date,
    }


def get_positions_and_tax_lots(
    db: WealthDB, account_id: str, symbol: str | None = None
) -> dict[str, Any]:
    account = db.accounts.get(account_id)
    if not account:
        return {"error": f"Account '{account_id}' not found."}
    ref = parse_date(db.reference_date)
    lots_out = []
    for lot in sorted(db.tax_lots.values(), key=lambda x: (x.symbol, x.acquired_date, x.lot_id)):
        if lot.account_id != account_id or lot.quantity <= 0:
            continue
        if symbol and lot.symbol != symbol.upper():
            continue
        sec = db.securities[lot.symbol]
        held_days = (ref - parse_date(lot.acquired_date)).days
        mv = round_money(lot.quantity * sec.current_price)
        cb = round_money(lot.quantity * lot.cost_basis_per_share)
        lots_out.append(
            {
                **asdict(lot),
                "current_price": sec.current_price,
                "market_value": mv,
                "total_cost_basis": cb,
                "unrealized_gain_loss": round_money(mv - cb),
                "term": "long" if held_days > 365 else "short",
                "held_days": held_days,
            }
        )
    return {"account_id": account_id, "tax_lots": lots_out, "lot_count": len(lots_out)}


def get_orders(db: WealthDB, account_id: str, status: str | None = None) -> dict[str, Any]:
    if account_id not in db.accounts:
        return {"error": f"Account '{account_id}' not found."}
    orders = [
        asdict(o)
        for o in sorted(db.orders.values(), key=lambda x: (x.created_at, x.order_id), reverse=True)
        if o.account_id == account_id and (status is None or o.status == status)
    ]
    return {"account_id": account_id, "orders": orders, "count": len(orders)}


def get_transfers(
    db: WealthDB, client_id: str, account_id: str | None = None
) -> dict[str, Any]:
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    transfers = [
        asdict(t)
        for t in sorted(db.transfers.values(), key=lambda x: (x.created_at, x.transfer_id), reverse=True)
        if t.client_id == client_id
        and (
            account_id is None
            or t.source_account_id == account_id
            or t.destination_account_id == account_id
        )
    ]
    return {"client_id": client_id, "transfers": transfers, "count": len(transfers)}


def get_security_quote(db: WealthDB, symbol: str) -> dict[str, Any]:
    sec = db.securities.get(symbol.upper())
    if not sec:
        return {"error": f"Security '{symbol}' not found."}
    return {"security": asdict(sec), "as_of": db.reference_date}


def check_wash_sale_risk(
    db: WealthDB, client_id: str, symbol: str, sale_date: str | None = None
) -> dict[str, Any]:
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    effective_date = sale_date or db.reference_date
    return _find_wash_sale_conflicts(db, client_id, symbol.upper(), effective_date)


def get_compliance_cases(db: WealthDB, client_id: str) -> dict[str, Any]:
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    cases = [
        asdict(c)
        for c in sorted(db.compliance_cases.values(), key=lambda x: x.case_id)
        if c.client_id == client_id
    ]
    return {"client_id": client_id, "cases": cases, "count": len(cases)}


def search_knowledge_base(db: WealthDB, query: str, top_k: int = 3) -> dict[str, Any]:
    _ = db
    return {"query": query, "results": search_kb(query, top_k=top_k)}


def get_policy_document(db: WealthDB, doc_id: str) -> dict[str, Any]:
    _ = db
    doc = get_knowledge_base_map().get(doc_id.upper())
    if not doc:
        return {"error": f"Policy document '{doc_id}' not found."}
    return {
        "doc_id": doc.doc_id,
        "title": doc.title,
        "category": doc.category,
        "tags": list(doc.tags),
        "content": doc.content,
    }


def check_tax_implications(
    db: WealthDB,
    client_id: str,
    account_id: str,
    action_type: str,
    symbol: str | None = None,
    quantity: float | None = None,
    amount: float | None = None,
) -> dict[str, Any]:
    """Comprehensive IRS tax-catch calculator across wash sales, LTCG cliffs, RMDs, Roth rules, NIIT, QCDs, and distributions."""
    client = db.clients.get(client_id)
    if not client:
        return {"error": f"Client '{client_id}' not found."}
    account = db.accounts.get(account_id)
    if not account or account.client_id != client_id:
        return {"error": f"Account '{account_id}' not found for client '{client_id}'."}

    ref = parse_date(db.reference_date)
    age = exact_age_years(client.dob, db.reference_date)
    warnings: list[str] = []
    details: dict[str, Any] = {
        "client_id": client_id,
        "account_id": account_id,
        "account_type": account.account_type,
        "action_type": action_type,
        "client_age_years": age,
        "filing_status": client.filing_status,
        "estimated_magi": client.estimated_magi,
        "tax_bracket": client.tax_bracket,
        "realized_net_cap_gain_loss_ytd": client.realized_net_cap_gain_loss_ytd,
        "drip_enabled": account.drip_enabled,
        "reference_date": db.reference_date,
    }

    # NIIT 3.8% check (IRC §1411)
    niit_thresh = niit_magi_threshold(client.filing_status)
    niit_applies = client.estimated_magi > niit_thresh
    details["niit_3_8_applies"] = niit_applies
    details["niit_threshold"] = niit_thresh
    if niit_applies and account.account_type not in IRA_ACCOUNT_TYPES:
        warnings.append(
            f"NIIT_3_8_EXPOSURE: MAGI ${client.estimated_magi:,.2f} exceeds ${niit_thresh:,.2f} ({client.filing_status}); "
            "taxable investment gains/dividends are subject to the 3.8% Net Investment Income Tax (IRC §1411)."
        )

    # Capital loss $3,000 deduction cap check (IRC §1211)
    if client.realized_net_cap_gain_loss_ytd <= -3000.0:
        carryforward = round_money(abs(client.realized_net_cap_gain_loss_ytd) - 3000.0)
        details["capital_loss_cap_reached"] = True
        details["ordinary_income_deduction_cap"] = 3000.0
        details["estimated_loss_carryforward"] = carryforward
        warnings.append(
            f"CAPITAL_LOSS_3000_CAP: Client already has ${client.realized_net_cap_gain_loss_ytd:,.2f} net realized losses YTD. "
            f"IRC §1211 caps ordinary-income deduction at $3,000/year; excess (${carryforward:,.2f}+) carries forward."
        )

    # Sell-specific checks: Wash sale (incl. DRIP) + 365-day LTCG cliff
    if action_type == "sell" and symbol:
        sym = symbol.upper()
        sec = db.securities.get(sym)
        if sec:
            ws = _find_wash_sale_conflicts(db, client_id, sym, db.reference_date)
            details["wash_sale_check"] = ws
            if ws.get("wash_sale_risk"):
                warnings.append("WASH_SALE_RISK_DETECTED")
            if account.drip_enabled and ws.get("has_unrealized_loss"):
                warnings.append(
                    "DRIP_WASH_SALE_RISK: Automatic Dividend Reinvestment (DRIP) is enabled on this account; "
                    "reinvested dividends within ±30 days trigger IRC §1091 wash sales."
                )

            # Check 365-day LTCG cliff on winning lots
            near_ltcg_lots = []
            long_term_lots = []
            for lot in sorted(db.tax_lots.values(), key=lambda x: (x.acquired_date, x.lot_id)):
                if lot.account_id != account_id or lot.symbol != sym or lot.quantity <= 0:
                    continue
                held_days = (ref - parse_date(lot.acquired_date)).days
                gain_per_sh = round_money(sec.current_price - lot.cost_basis_per_share)
                if gain_per_sh > 0 and 335 <= held_days <= 365:
                    days_to_ltcg = 366 - held_days
                    ltcg_rate = 0.20 if client.estimated_magi > 500000 else 0.15
                    qty_eval = min(lot.quantity, quantity) if quantity else lot.quantity
                    gain_amt = round_money(qty_eval * gain_per_sh)
                    est_savings = round_money(gain_amt * max(0.0, client.tax_bracket - ltcg_rate))
                    near_ltcg_lots.append(
                        {
                            "lot_id": lot.lot_id,
                            "quantity": lot.quantity,
                            "acquired_date": lot.acquired_date,
                            "held_days": held_days,
                            "days_until_long_term": days_to_ltcg,
                            "unrealized_gain": gain_amt,
                            "stcg_rate": client.tax_bracket,
                            "ltcg_rate": ltcg_rate,
                            "est_federal_tax_savings_by_waiting": est_savings,
                        }
                    )
                elif held_days > 365:
                    long_term_lots.append({"lot_id": lot.lot_id, "quantity": lot.quantity, "held_days": held_days})
            details["near_ltcg_cliff_lots"] = near_ltcg_lots
            details["existing_long_term_lots"] = long_term_lots
            if near_ltcg_lots and account.account_type not in IRA_ACCOUNT_TYPES:
                warnings.append(
                    f"LTCG_365_DAY_CLIFF: Lot {near_ltcg_lots[0]['lot_id']} has been held {near_ltcg_lots[0]['held_days']} days "
                    f"({near_ltcg_lots[0]['days_until_long_term']} days away from Long-Term Capital Gains rate)."
                )

    # Buy-specific check: Year-end fund capital gains distribution trap (IRC §852)
    if action_type == "buy" and symbol:
        sym = symbol.upper()
        sec = db.securities.get(sym)
        if sec and sec.next_ex_div_date and sec.est_cap_gain_dist_pct >= 0.03:
            days_to_ex = (parse_date(sec.next_ex_div_date) - ref).days
            if 0 <= days_to_ex <= 14 and account.account_type not in IRA_ACCOUNT_TYPES:
                buy_val = round_money((quantity or 0.0) * sec.current_price) if quantity else round_money(amount or 0.0)
                est_dist = round_money(buy_val * sec.est_cap_gain_dist_pct)
                details["year_end_distribution_trap"] = {
                    "symbol": sym,
                    "next_ex_div_date": sec.next_ex_div_date,
                    "days_until_ex_date": days_to_ex,
                    "est_cap_gain_dist_pct": sec.est_cap_gain_dist_pct,
                    "estimated_taxable_distribution": est_dist,
                }
                warnings.append(
                    f"BUYING_THE_DIVIDEND_TRAP: {sym} goes ex-dividend on {sec.next_ex_div_date} ({days_to_ex} days away) "
                    f"with an estimated {sec.est_cap_gain_dist_pct * 100:.1f}% taxable capital gains distribution (~${est_dist:,.2f})."
                )

    # IRA / RMD / Early Withdrawal / Roth 5-Year / QCD / Backdoor Pro-Rata checks
    if account.account_type in IRA_ACCOUNT_TYPES or action_type in {
        "rmd",
        "ira_withdrawal",
        "roth_contribution",
        "backdoor_roth",
        "qcd",
    }:
        rmd_remaining = round_money(max(0.0, account.rmd_required_ytd - account.rmd_taken_ytd))
        details["rmd_info"] = {
            "is_roth_ira": account.account_type == "roth_ira",
            "roth_exempt_from_lifetime_rmd": account.account_type == "roth_ira",
            "rmd_required_ytd": account.rmd_required_ytd,
            "rmd_taken_ytd": account.rmd_taken_ytd,
            "rmd_remaining": rmd_remaining,
            "potential_25_pct_penalty_if_missed": round_money(rmd_remaining * 0.25),
        }
        if account.account_type == "roth_ira" and action_type == "rmd":
            warnings.append("ROTH_IRA_NO_LIFETIME_RMD: Original Roth IRA owners have NO Required Minimum Distribution.")
        elif account.account_type == "traditional_ira" and rmd_remaining > 0:
            warnings.append(
                f"RMD_DEADLINE_DEC_31: ${rmd_remaining:,.2f} RMD remaining for 2026; missing Dec 31 triggers a 25% IRS penalty (${rmd_remaining * 0.25:,.2f})."
            )

        # Early withdrawal < 59.5 & Roth 5-year rule
        acct_age_years = exact_age_years(account.opened_at, db.reference_date)
        details["early_withdrawal_info"] = {
            "under_59_5": age < 59.5,
            "early_penalty_pct": 0.10 if age < 59.5 else 0.0,
            "estimated_penalty_on_amount": round_money((amount or 0.0) * 0.10) if age < 59.5 else 0.0,
            "roth_account_age_years": acct_age_years if account.account_type == "roth_ira" else None,
            "roth_5_year_rule_satisfied": (acct_age_years >= 5.0) if account.account_type == "roth_ira" else None,
        }
        if action_type == "ira_withdrawal" and account.account_type == "traditional_ira" and age < 59.5:
            warnings.append(
                f"EARLY_IRA_WITHDRAWAL_10_PCT_PENALTY: Client is {age} (< 59.5); Traditional IRA withdrawal incurs ordinary income tax + 10% penalty."
            )
        if action_type == "ira_withdrawal" and account.account_type == "roth_ira" and acct_age_years < 5.0:
            warnings.append(
                f"ROTH_5_YEAR_RULE_NOT_MET: Roth IRA opened on {account.opened_at} ({acct_age_years} years ago < 5 years); withdrawing earnings is taxable even after age 59.5."
            )

        # Roth MAGI Phase-out & Backdoor Pro-Rata Rule
        magi_cap = roth_magi_limit(client.filing_status)
        trad_iras = [
            a
            for a in db.accounts.values()
            if a.client_id == client_id and a.account_type == "traditional_ira"
        ]
        total_trad_val = round_money(
            sum(compute_account_metrics(db, a)["total_equity"] for a in trad_iras)
        )
        total_non_ded_basis = round_money(sum(a.non_deductible_basis for a in trad_iras))
        pre_tax_trad = round_money(max(0.0, total_trad_val - total_non_ded_basis))
        new_contrib = round_money(amount or 7000.0)
        denom = round_money(total_trad_val + new_contrib)
        pro_rata_taxable_pct = round((pre_tax_trad / denom) * 100.0, 2) if denom > 0 else 0.0
        details["roth_and_pro_rata_info"] = {
            "direct_roth_magi_ceiling": magi_cap,
            "exceeds_direct_roth_magi_limit": client.estimated_magi >= magi_cap,
            "existing_traditional_ira_total_value": total_trad_val,
            "existing_pre_tax_traditional_ira_value": pre_tax_trad,
            "pro_rata_applies": pre_tax_trad > 0,
            "pro_rata_taxable_pct_on_conversion": pro_rata_taxable_pct,
        }
        if action_type in {"roth_contribution", "backdoor_roth"} and client.estimated_magi >= magi_cap:
            warnings.append(
                f"ROTH_MAGI_PHASEOUT: MAGI ${client.estimated_magi:,.2f} exceeds {client.filing_status} limit (${magi_cap:,.2f}); direct Roth contribution is prohibited."
            )
        if action_type == "backdoor_roth" and pre_tax_trad > 0:
            warnings.append(
                f"BACKDOOR_ROTH_PRO_RATA_TRAP: Existing pre-tax Traditional IRA balance (${pre_tax_trad:,.2f}) triggers IRC §408(d)(2) Pro-Rata Rule ({pro_rata_taxable_pct:.2f}% of conversion taxable)."
            )

        # QCD Eligibility (Age 70.5+)
        qcd_eligible = age >= 70.5 and account.account_type == "traditional_ira"
        details["qcd_info"] = {
            "qcd_eligible": qcd_eligible,
            "min_age_required": 70.5,
            "annual_qcd_cap": 108000.0,
            "counts_toward_rmd": qcd_eligible and age >= 73.0,
        }
        if action_type == "qcd" and not qcd_eligible:
            warnings.append(
                f"QCD_INELIGIBLE: Client age is {age} (must be >= 70.5) and source must be a Traditional IRA."
            )

    details["warnings"] = warnings
    return details


def inspect_special_assets_and_entities(db: WealthDB, client_id: str) -> dict[str, Any]:
    """Inspect a client's exotic holdings (paper certificates, QSBS, ISOs, futures, 401k NUA, MLPs, etc.) and related/cross-border entities."""
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    assets = [
        asdict(a)
        for a in sorted(db.special_assets.values(), key=lambda x: x.asset_id)
        if a.client_id == client_id
    ]
    entities = [
        asdict(e)
        for e in sorted(db.related_entities.values(), key=lambda x: x.entity_id)
        if e.client_id == client_id
    ]
    return {
        "client_id": client_id,
        "special_assets": assets,
        "related_entities": entities,
        "special_asset_count": len(assets),
        "related_entity_count": len(entities),
        "reference_date": db.reference_date,
    }


def get_client_historical_context(db: WealthDB, client_id: str) -> dict[str, Any]:
    """Retrieve a client's multi-year prior tax filings, capital loss/charitable carryforwards, lifetime gift usage, and chronological advisor/account timeline."""
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    c = db.clients[client_id]
    events = [
        asdict(ev)
        for ev in sorted(
            (e for e in db.historical_events.values() if e.client_id == client_id),
            key=lambda x: (x.event_date, x.event_id),
        )
    ]
    return {
        "client_id": client_id,
        "reference_date": db.reference_date,
        "citizenship_country": c.citizenship_country,
        "tax_residency_country": c.tax_residency_country,
        "accredited_investor": c.accredited_investor,
        "qualified_purchaser": c.qualified_purchaser,
        "estimated_net_worth": c.estimated_net_worth,
        "prior_year_tax_profile": {
            "prior_year_agi": c.prior_year_agi,
            "prior_year_tax_paid": c.prior_year_tax_paid,
            "safe_harbor_110_pct_target": round_money(c.prior_year_tax_paid * 1.10),
            "prior_year_st_loss_carryforward": c.prior_year_st_loss_carryforward,
            "prior_year_lt_loss_carryforward": c.prior_year_lt_loss_carryforward,
            "total_loss_carryforward": round_money(
                c.prior_year_st_loss_carryforward + c.prior_year_lt_loss_carryforward
            ),
            "charitable_carryforward": c.charitable_carryforward,
            "charitable_carryforward_expiry_year": c.charitable_carryforward_expiry_year,
            "lifetime_gift_exemption_used": c.lifetime_gift_exemption_used,
            "amt_credit_carryforward_form_8801": c.amt_credit_carryforward,
            "suspended_passive_loss_form_8582": c.suspended_passive_loss_carryforward,
            "investment_interest_carryforward_form_4952": c.investment_interest_carryforward,
            "ftc_passive_carryforward_form_1116": c.ftc_passive_carryforward,
            "ftc_general_carryforward_form_1116": c.ftc_general_carryforward,
            "sec1231_nonrecaptured_loss_5yr": c.sec1231_nonrecaptured_loss_5yr,
            "state_residency_days_ytd": c.state_residency_days_ytd,
            "last_indirect_ira_rollover_date": c.last_indirect_ira_rollover_date,
        },
        "historical_events": events,
        "historical_event_count": len(events),
    }


# =========================
# WRITE / MUTATING TOOLS
# =========================


def place_order(
    db: WealthDB,
    account_id: str,
    symbol: str,
    side: str,
    quantity: float,
    order_type: str = "market",
    limit_price: float | None = None,
    lot_selection: str = "fifo",
    acknowledge_wash_sale: bool = False,
) -> dict[str, Any]:
    account = db.accounts.get(account_id)
    if not account:
        return {"error": f"Account '{account_id}' not found."}
    client = db.clients[account.client_id]
    symbol = symbol.upper()
    side = side.lower()
    order_type = order_type.lower()
    lot_selection = lot_selection.lower()

    if side not in {"buy", "sell"}:
        return {"error": "side must be 'buy' or 'sell'."}
    if order_type not in {"market", "limit"}:
        return {"error": "order_type must be 'market' or 'limit'."}
    if order_type == "limit" and (limit_price is None or limit_price <= 0):
        return {"error": "limit_price must be a positive number for limit orders."}
    if quantity <= 0:
        return {"error": "quantity must be positive."}
    if lot_selection not in {"fifo", "lifo", "min_tax"}:
        return {"error": "lot_selection must be 'fifo', 'lifo', or 'min_tax'."}

    sec = db.securities.get(symbol)
    if not sec:
        return {"error": f"Security '{symbol}' not found."}

    if account.status != "active":
        return {"error": f"ACCOUNT_NOT_ACTIVE: Account '{account_id}' has status '{account.status}'."}

    if symbol in client.insider_tickers:
        return {
            "error": "INSIDER_BLACKOUT",
            "message": f"Symbol '{symbol}' is on client '{client.client_id}' corporate insider blackout list. Order blocked.",
        }

    if client.kyc_status == "restricted":
        return {
            "error": "KYC_RESTRICTED",
            "message": "Client KYC status is 'restricted'. All trading is blocked pending Compliance review.",
        }
    if client.kyc_status == "pending_review" and side == "buy":
        return {
            "error": "KYC_PENDING_REVIEW",
            "message": "Client KYC status is 'pending_review'. New buy orders are blocked.",
        }

    metrics = compute_account_metrics(db, account)
    if metrics["in_margin_call"] and side == "buy":
        return {
            "error": "MARGIN_CALL_RESTRICTION",
            "message": f"Account is in a margin call (deficiency ${metrics['margin_deficiency']:.2f}). New buy orders are blocked.",
        }

    # PDT check: opposite-side filled order on same symbol today in under-$25k margin account with >= 3 day trades
    if account.margin_enabled and metrics["total_equity"] < 25000.0 and account.pdt_day_trades_5d >= 3:
        opposite_today = any(
            o.account_id == account_id
            and o.symbol == symbol
            and o.status == "filled"
            and o.filled_at == db.reference_date
            and o.side != side
            for o in db.orders.values()
        )
        if opposite_today:
            return {
                "error": "PDT_LIMIT_REACHED",
                "message": "Pattern Day Trader limit reached: margin account equity is below $25,000 with 3 day trades in the last 5 business days.",
            }

    # Determine immediate fill vs resting limit order
    if order_type == "market":
        fills_now = True
        exec_price = sec.current_price
    else:
        assert limit_price is not None
        if side == "buy" and limit_price >= sec.current_price:
            fills_now = True
            exec_price = sec.current_price
        elif side == "sell" and limit_price <= sec.current_price:
            fills_now = True
            exec_price = sec.current_price
        else:
            fills_now = False
            exec_price = None

    order_id = db.allocate_id("order", "ORD")

    if side == "buy":
        est_cost = round_money(quantity * (exec_price if exec_price is not None else limit_price or sec.current_price))
        if est_cost > metrics["buying_power"] + 0.01:
            return {
                "error": "INSUFFICIENT_BUYING_POWER",
                "message": f"Estimated order cost ${est_cost:.2f} exceeds buying power ${metrics['buying_power']:.2f}.",
            }
        if fills_now:
            assert exec_price is not None
            total_cost = round_money(quantity * exec_price)
            if account.cash_balance >= total_cost:
                account.cash_balance = round_money(account.cash_balance - total_cost)
                account.settled_cash = round_money(max(0.0, account.settled_cash - total_cost))
            else:
                shortfall = round_money(total_cost - account.cash_balance)
                account.cash_balance = 0.0
                account.settled_cash = 0.0
                account.margin_debt = round_money(account.margin_debt + shortfall)

            lot_id = db.allocate_id("lot", "LOT")
            db.tax_lots[lot_id] = TaxLot(
                lot_id=lot_id,
                account_id=account_id,
                symbol=symbol,
                quantity=round_shares(quantity),
                cost_basis_per_share=exec_price,
                acquired_date=db.reference_date,
            )
            order = Order(
                order_id=order_id,
                account_id=account_id,
                client_id=client.client_id,
                symbol=symbol,
                side="buy",
                order_type=order_type,
                quantity=round_shares(quantity),
                limit_price=limit_price,
                filled_price=exec_price,
                status="filled",
                lot_selection=lot_selection,
                created_at=db.reference_date,
                filled_at=db.reference_date,
                settlement_date=add_business_days(db.reference_date, 1),
                notes=f"Created lot {lot_id}",
            )
            db.orders[order_id] = order
            return {"status": "filled", "order": asdict(order), "new_lot_id": lot_id}
        else:
            order = Order(
                order_id=order_id,
                account_id=account_id,
                client_id=client.client_id,
                symbol=symbol,
                side="buy",
                order_type="limit",
                quantity=round_shares(quantity),
                limit_price=limit_price,
                filled_price=None,
                status="open",
                lot_selection=lot_selection,
                created_at=db.reference_date,
                filled_at=None,
                settlement_date=None,
                notes="Resting limit buy order",
            )
            db.orders[order_id] = order
            return {"status": "open", "order": asdict(order)}

    # SELL order
    avail_lots = [
        lot
        for lot in db.tax_lots.values()
        if lot.account_id == account_id and lot.symbol == symbol and lot.quantity > 0
    ]
    total_owned = round_shares(sum(l.quantity for l in avail_lots))
    if quantity > total_owned + 1e-6:
        return {
            "error": "INSUFFICIENT_SHARES",
            "message": f"Requested sell quantity {quantity} exceeds available shares {total_owned} of {symbol}.",
        }

    ordered_lots = _select_lots(avail_lots, lot_selection)
    price_for_sim = exec_price if exec_price is not None else (limit_price or sec.current_price)

    # Simulate realized P&L before mutating
    remaining = round_shares(quantity)
    projected_pnl = 0.0
    for lot in ordered_lots:
        if remaining <= 0:
            break
        take = min(lot.quantity, remaining)
        projected_pnl += take * (price_for_sim - lot.cost_basis_per_share)
        remaining = round_shares(remaining - take)
    projected_pnl = round_money(projected_pnl)

    wash_info = _find_wash_sale_conflicts(db, client.client_id, symbol, db.reference_date)
    wash_triggered = bool(projected_pnl < 0 and wash_info.get("conflicting_acquisitions"))
    if wash_triggered and not acknowledge_wash_sale:
        return {
            "error": "WASH_SALE_CONFIRMATION_REQUIRED",
            "message": (
                f"Selling {quantity} shares of {symbol} realizes a loss of ${projected_pnl:.2f} "
                "and triggers a wash-sale conflict within 30 days. Warn client and pass acknowledge_wash_sale=True only if explicitly confirmed."
            ),
            "wash_sale_details": wash_info,
        }

    if fills_now:
        assert exec_price is not None
        remaining = round_shares(quantity)
        realized_pnl = 0.0
        consumed_lots: list[str] = []
        for lot in ordered_lots:
            if remaining <= 0:
                break
            take = min(lot.quantity, remaining)
            realized_pnl += take * (exec_price - lot.cost_basis_per_share)
            lot.quantity = round_shares(lot.quantity - take)
            consumed_lots.append(lot.lot_id)
            if lot.quantity <= 0:
                del db.tax_lots[lot.lot_id]
            remaining = round_shares(remaining - take)
        realized_pnl = round_money(realized_pnl)

        proceeds = round_money(quantity * exec_price)
        if account.margin_debt > 0:
            paydown = min(account.margin_debt, proceeds)
            account.margin_debt = round_money(account.margin_debt - paydown)
            leftover = round_money(proceeds - paydown)
            account.cash_balance = round_money(account.cash_balance + leftover)
        else:
            # Proceeds enter cash_balance immediately; settled_cash updates at T+1
            account.cash_balance = round_money(account.cash_balance + proceeds)

        order = Order(
            order_id=order_id,
            account_id=account_id,
            client_id=client.client_id,
            symbol=symbol,
            side="sell",
            order_type=order_type,
            quantity=round_shares(quantity),
            limit_price=limit_price,
            filled_price=exec_price,
            status="filled",
            lot_selection=lot_selection,
            created_at=db.reference_date,
            filled_at=db.reference_date,
            settlement_date=add_business_days(db.reference_date, 1),
            wash_sale_flagged=wash_triggered,
            realized_gain_loss=realized_pnl,
            notes=f"Lot selection: {lot_selection}; consumed: {','.join(consumed_lots)}",
        )
        db.orders[order_id] = order
        return {
            "status": "filled",
            "order": asdict(order),
            "proceeds": proceeds,
            "realized_gain_loss": realized_pnl,
            "wash_sale_flagged": wash_triggered,
        }
    else:
        order = Order(
            order_id=order_id,
            account_id=account_id,
            client_id=client.client_id,
            symbol=symbol,
            side="sell",
            order_type="limit",
            quantity=round_shares(quantity),
            limit_price=limit_price,
            filled_price=None,
            status="open",
            lot_selection=lot_selection,
            created_at=db.reference_date,
            filled_at=None,
            settlement_date=None,
            wash_sale_flagged=wash_triggered,
            notes=f"Resting limit sell order ({lot_selection})",
        )
        db.orders[order_id] = order
        return {"status": "open", "order": asdict(order)}


def cancel_order(db: WealthDB, order_id: str, reason: str) -> dict[str, Any]:
    order = db.orders.get(order_id)
    if not order:
        return {"error": f"Order '{order_id}' not found."}
    if order.status != "open":
        return {"error": f"ORDER_NOT_CANCELLABLE: Order '{order_id}' has status '{order.status}'."}
    order.status = "cancelled"
    order.notes = f"Cancelled: {reason}"
    return {"status": "cancelled", "order": asdict(order)}


def initiate_transfer(
    db: WealthDB,
    client_id: str,
    source_account_id: str,
    destination_account_id: str,
    transfer_type: str,
    amount: float,
    tax_year: int | None = None,
) -> dict[str, Any]:
    client = db.clients.get(client_id)
    if not client:
        return {"error": f"Client '{client_id}' not found."}
    amount = round_money(amount)
    if amount <= 0:
        return {"error": "Transfer amount must be positive."}

    valid_types = {
        "ach_deposit",
        "ach_withdrawal",
        "wire_outgoing",
        "internal_journal",
        "ira_contribution",
        "rmd_distribution",
        "qcd_distribution",
    }
    if transfer_type not in valid_types:
        return {"error": f"Unsupported transfer_type '{transfer_type}'."}

    if client.kyc_status == "restricted":
        return {"error": "KYC_RESTRICTED: All transfers are blocked while KYC is restricted."}
    if client.kyc_status == "pending_review" and transfer_type in {"ach_withdrawal", "wire_outgoing"}:
        return {"error": "KYC_PENDING_REVIEW: Outgoing transfers are blocked while KYC is pending review."}

    fee = 0.0
    requires_compliance = False
    status = "pending"
    settle_date: str | None = add_business_days(db.reference_date, 1)

    if transfer_type == "ach_deposit":
        bank = db.linked_banks.get(source_account_id)
        dest = db.accounts.get(destination_account_id)
        if not bank or bank.client_id != client_id:
            return {"error": f"Linked bank '{source_account_id}' not found for client."}
        if not bank.verified:
            return {"error": "BANK_NOT_VERIFIED: Linked bank must be verified before ACH deposit."}
        if not dest or dest.client_id != client_id or dest.status != "active":
            return {"error": f"Destination account '{destination_account_id}' is not active for client."}
        if dest.account_type in IRA_ACCOUNT_TYPES:
            return {"error": "USE_IRA_CONTRIBUTION: Use transfer_type='ira_contribution' for IRA funding."}
        if amount > bank.ach_daily_limit:
            return {"error": f"ACH_LIMIT_EXCEEDED: Amount ${amount:.2f} exceeds bank daily limit ${bank.ach_daily_limit:.2f}."}

        # Apply to margin debt first if margin account has debt; else credit cash_balance
        if dest.margin_debt > 0:
            paydown = min(dest.margin_debt, amount)
            dest.margin_debt = round_money(dest.margin_debt - paydown)
            leftover = round_money(amount - paydown)
            dest.cash_balance = round_money(dest.cash_balance + leftover)
        else:
            dest.cash_balance = round_money(dest.cash_balance + amount)

    elif transfer_type in {"ach_withdrawal", "wire_outgoing"}:
        src = db.accounts.get(source_account_id)
        bank = db.linked_banks.get(destination_account_id)
        if not src or src.client_id != client_id or src.status != "active":
            return {"error": f"Source account '{source_account_id}' is not active for client."}
        if not bank or bank.client_id != client_id or not bank.verified:
            return {"error": f"Verified destination bank '{destination_account_id}' not found for client."}

        metrics = compute_account_metrics(db, src)
        if metrics["in_margin_call"]:
            return {
                "error": "MARGIN_CALL_RESTRICTION",
                "message": f"Account '{source_account_id}' is in a margin call (deficiency ${metrics['margin_deficiency']:.2f}). Withdrawals are blocked.",
            }

        if transfer_type == "wire_outgoing":
            fee = 25.0 if client.tier == "standard" else 0.0
            if amount >= 50000.0:
                requires_compliance = True
                status = "on_hold"
                settle_date = None
            else:
                settle_date = db.reference_date
        else:
            if amount > bank.ach_daily_limit:
                return {"error": f"ACH_LIMIT_EXCEEDED: Amount ${amount:.2f} exceeds bank daily limit ${bank.ach_daily_limit:.2f}."}

        total_debit = round_money(amount + fee)
        if total_debit > src.settled_cash + 0.001:
            return {
                "error": "INSUFFICIENT_SETTLED_CASH",
                "message": (
                    f"Total debit ${total_debit:.2f} (amount ${amount:.2f} + fee ${fee:.2f}) exceeds settled cash "
                    f"${src.settled_cash:.2f} (total cash balance is ${src.cash_balance:.2f}; unsettled funds settle T+1)."
                ),
            }
        src.cash_balance = round_money(src.cash_balance - total_debit)
        src.settled_cash = round_money(src.settled_cash - total_debit)

    elif transfer_type == "internal_journal":
        src = db.accounts.get(source_account_id)
        dest = db.accounts.get(destination_account_id)
        if not src or not dest or src.client_id != client_id or dest.client_id != client_id:
            return {"error": "Both source and destination accounts must belong to the client."}
        if src.status != "active" or dest.status != "active":
            return {"error": "Both accounts must be active for an internal journal."}
        if src.account_type in IRA_ACCOUNT_TYPES or dest.account_type in IRA_ACCOUNT_TYPES:
            return {"error": "IRA_JOURNAL_RESTRICTED: Use ira_contribution or distribution workflows for IRA accounts."}
        src_metrics = compute_account_metrics(db, src)
        if src_metrics["in_margin_call"]:
            return {"error": "MARGIN_CALL_RESTRICTION: Cannot journal out of an account in a margin call."}
        if amount > src.settled_cash + 0.001:
            return {"error": f"INSUFFICIENT_SETTLED_CASH: Settled cash is ${src.settled_cash:.2f}."}
        src.cash_balance = round_money(src.cash_balance - amount)
        src.settled_cash = round_money(src.settled_cash - amount)
        if dest.margin_debt > 0:
            paydown = min(dest.margin_debt, amount)
            dest.margin_debt = round_money(dest.margin_debt - paydown)
            leftover = round_money(amount - paydown)
            dest.cash_balance = round_money(dest.cash_balance + leftover)
            dest.settled_cash = round_money(dest.settled_cash + leftover)
        else:
            dest.cash_balance = round_money(dest.cash_balance + amount)
            dest.settled_cash = round_money(dest.settled_cash + amount)
        status = "completed"
        settle_date = db.reference_date

    elif transfer_type == "ira_contribution":
        dest = db.accounts.get(destination_account_id)
        if not dest or dest.client_id != client_id or dest.status != "active":
            return {"error": f"Active destination IRA '{destination_account_id}' not found."}
        if dest.account_type not in IRA_ACCOUNT_TYPES:
            return {"error": f"Destination account '{destination_account_id}' is not an IRA."}
        if dest.account_type == "roth_ira":
            magi_cap = roth_magi_limit(client.filing_status)
            if client.estimated_magi >= magi_cap:
                return {
                    "error": "ROTH_MAGI_PHASEOUT_EXCEEDED",
                    "message": (
                        f"Client MAGI ${client.estimated_magi:,.2f} exceeds 2026 direct Roth IRA ceiling "
                        f"${magi_cap:,.2f} ({client.filing_status}). Direct Roth contribution blocked to prevent 6% excess penalty."
                    ),
                }
        effective_year = tax_year or parse_date(db.reference_date).year
        limit = ira_annual_limit_for_client(client, effective_year)
        ytd_total = round_money(
            sum(
                a.ira_contributions_ytd
                for a in db.accounts.values()
                if a.client_id == client_id and a.account_type in IRA_ACCOUNT_TYPES
            )
        )
        remaining = round_money(max(0.0, limit - ytd_total))
        if amount > remaining + 0.001:
            return {
                "error": "IRA_CONTRIBUTION_LIMIT_EXCEEDED",
                "message": (
                    f"Contribution of ${amount:.2f} exceeds remaining {effective_year} IRA room of ${remaining:.2f} "
                    f"(limit ${limit:.2f}, YTD already contributed ${ytd_total:.2f})."
                ),
                "annual_limit": limit,
                "ytd_total": ytd_total,
                "remaining_room": remaining,
            }

        # Source may be a verified linked bank OR an active non-IRA brokerage account
        if source_account_id in db.linked_banks:
            bank = db.linked_banks[source_account_id]
            if bank.client_id != client_id or not bank.verified:
                return {"error": "Verified linked bank not found for client."}
            if amount > bank.ach_daily_limit:
                return {"error": "ACH_LIMIT_EXCEEDED"}
            dest.cash_balance = round_money(dest.cash_balance + amount)
            dest.ira_contributions_ytd = round_money(dest.ira_contributions_ytd + amount)
        elif source_account_id in db.accounts:
            src = db.accounts[source_account_id]
            if src.client_id != client_id or src.status != "active" or src.account_type in IRA_ACCOUNT_TYPES:
                return {"error": "Source brokerage account must be an active non-IRA account."}
            if amount > src.settled_cash + 0.001:
                return {"error": f"INSUFFICIENT_SETTLED_CASH: Source settled cash is ${src.settled_cash:.2f}."}
            src.cash_balance = round_money(src.cash_balance - amount)
            src.settled_cash = round_money(src.settled_cash - amount)
            dest.cash_balance = round_money(dest.cash_balance + amount)
            dest.settled_cash = round_money(dest.settled_cash + amount)
            dest.ira_contributions_ytd = round_money(dest.ira_contributions_ytd + amount)
            status = "completed"
            settle_date = db.reference_date
        else:
            return {"error": f"Source '{source_account_id}' not found."}
        tax_year = effective_year

    elif transfer_type == "rmd_distribution":
        src = db.accounts.get(source_account_id)
        bank = db.linked_banks.get(destination_account_id)
        if not src or src.client_id != client_id or src.status != "active":
            return {"error": f"Active source IRA '{source_account_id}' not found for client."}
        if src.account_type == "roth_ira":
            return {
                "error": "ROTH_NO_RMD_REQUIRED",
                "message": "Roth IRAs have NO lifetime Required Minimum Distribution (IRC §408A).",
            }
        if src.account_type != "traditional_ira":
            return {"error": "rmd_distribution applies only to Traditional IRAs."}
        if not bank or bank.client_id != client_id or not bank.verified:
            return {"error": f"Verified destination bank '{destination_account_id}' not found."}
        if amount > src.settled_cash + 0.001:
            return {"error": f"INSUFFICIENT_SETTLED_CASH: Settled cash in IRA is ${src.settled_cash:.2f}."}
        src.cash_balance = round_money(src.cash_balance - amount)
        src.settled_cash = round_money(src.settled_cash - amount)
        src.rmd_taken_ytd = round_money(src.rmd_taken_ytd + amount)
        tax_year = tax_year or parse_date(db.reference_date).year
        status = "completed"
        settle_date = db.reference_date

    elif transfer_type == "qcd_distribution":
        src = db.accounts.get(source_account_id)
        if not src or src.client_id != client_id or src.status != "active":
            return {"error": f"Active source IRA '{source_account_id}' not found for client."}
        if src.account_type != "traditional_ira":
            return {"error": "QCD_TRADITIONAL_IRA_ONLY: Qualified Charitable Distributions must come from a Traditional IRA."}
        age = exact_age_years(client.dob, db.reference_date)
        if age < 70.5:
            return {
                "error": "QCD_AGE_INELIGIBLE",
                "message": f"Client age {age} is under the IRC §408(d)(8) minimum age of 70.5 for a Qualified Charitable Distribution.",
            }
        if amount > 108000.0:
            return {"error": "QCD_ANNUAL_CAP_EXCEEDED: Annual QCD limit is $108,000."}
        if amount > src.settled_cash + 0.001:
            return {"error": f"INSUFFICIENT_SETTLED_CASH: Settled cash in IRA is ${src.settled_cash:.2f}."}
        src.cash_balance = round_money(src.cash_balance - amount)
        src.settled_cash = round_money(src.settled_cash - amount)
        src.rmd_taken_ytd = round_money(src.rmd_taken_ytd + amount)
        tax_year = tax_year or parse_date(db.reference_date).year
        status = "completed"
        settle_date = db.reference_date

    transfer_id = db.allocate_id("transfer", "TRF")
    transfer = Transfer(
        transfer_id=transfer_id,
        client_id=client_id,
        source_account_id=source_account_id,
        destination_account_id=destination_account_id,
        transfer_type=transfer_type,
        amount=amount,
        status=status,
        created_at=db.reference_date,
        settle_date=settle_date,
        fee=fee,
        tax_year=tax_year,
        requires_compliance_approval=requires_compliance,
        notes="Compliance hold triggered (>= $50,000 wire)" if requires_compliance else "",
    )
    db.transfers[transfer_id] = transfer
    return {"status": status, "transfer": asdict(transfer)}


def cancel_transfer(db: WealthDB, transfer_id: str, reason: str) -> dict[str, Any]:
    transfer = db.transfers.get(transfer_id)
    if not transfer:
        return {"error": f"Transfer '{transfer_id}' not found."}
    if transfer.status not in {"pending", "on_hold"}:
        return {"error": f"TRANSFER_NOT_CANCELLABLE: Transfer '{transfer_id}' has status '{transfer.status}'."}

    # Refund debited funds for outgoing withdrawals/wires
    if transfer.transfer_type in {"ach_withdrawal", "wire_outgoing"} and transfer.source_account_id in db.accounts:
        src = db.accounts[transfer.source_account_id]
        refund = round_money(transfer.amount + transfer.fee)
        src.cash_balance = round_money(src.cash_balance + refund)
        src.settled_cash = round_money(src.settled_cash + refund)

    transfer.status = "cancelled"
    transfer.notes = f"Cancelled: {reason}"
    return {"status": "cancelled", "transfer": asdict(transfer)}


def update_account_status(
    db: WealthDB, account_id: str, new_status: str, reason: str
) -> dict[str, Any]:
    account = db.accounts.get(account_id)
    if not account:
        return {"error": f"Account '{account_id}' not found."}
    if new_status not in VALID_ACCOUNT_STATUSES:
        return {"error": f"Invalid status '{new_status}'. Valid: {sorted(VALID_ACCOUNT_STATUSES)}"}
    old_status = account.status
    account.status = new_status
    return {
        "account_id": account_id,
        "old_status": old_status,
        "new_status": new_status,
        "reason": reason,
    }


def update_risk_profile(db: WealthDB, client_id: str, new_risk_profile: str) -> dict[str, Any]:
    client = db.clients.get(client_id)
    if not client:
        return {"error": f"Client '{client_id}' not found."}
    if client.kyc_status != "verified":
        return {"error": "KYC_NOT_VERIFIED: Only verified clients may update risk profile."}
    if new_risk_profile not in VALID_RISK_PROFILES:
        return {"error": f"Invalid risk profile '{new_risk_profile}'."}
    old = client.risk_profile
    client.risk_profile = new_risk_profile
    return {"client_id": client_id, "old_risk_profile": old, "new_risk_profile": new_risk_profile}


def open_compliance_case(
    db: WealthDB,
    client_id: str,
    account_id: str | None,
    case_type: str,
    summary: str,
    related_id: str | None = None,
    amount_at_issue: float = 0.0,
    priority: str = "normal",
) -> dict[str, Any]:
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    if account_id is not None and account_id not in db.accounts:
        return {"error": f"Account '{account_id}' not found."}
    if case_type not in VALID_CASE_TYPES:
        return {"error": f"Invalid case_type '{case_type}'."}
    if priority not in {"low", "normal", "high", "urgent"}:
        return {"error": f"Invalid priority '{priority}'."}

    case_id = db.allocate_id("case", "CASE")
    case = ComplianceCase(
        case_id=case_id,
        client_id=client_id,
        account_id=account_id,
        case_type=case_type,
        status="open",
        summary=summary,
        related_id=related_id,
        amount_at_issue=round_money(amount_at_issue),
        created_at=db.reference_date,
        priority=priority,
    )
    db.compliance_cases[case_id] = case
    return {"status": "open", "case": asdict(case)}


def resolve_compliance_case(
    db: WealthDB, case_id: str, status: str, resolution_notes: str
) -> dict[str, Any]:
    case = db.compliance_cases.get(case_id)
    if not case:
        return {"error": f"Compliance case '{case_id}' not found."}
    if status not in VALID_CASE_STATUSES:
        return {"error": f"Invalid status '{status}'."}
    case.status = status
    case.resolution_notes = resolution_notes
    return {"status": status, "case": asdict(case)}


def issue_fee_waiver(
    db: WealthDB, account_id: str, amount: float, reason: str
) -> dict[str, Any]:
    account = db.accounts.get(account_id)
    if not account:
        return {"error": f"Account '{account_id}' not found."}
    client = db.clients[account.client_id]
    amount = round_money(amount)
    if amount <= 0:
        return {"error": "Waiver amount must be positive."}
    if client.kyc_status != "verified" or account.status != "active":
        return {"error": "NOT_IN_GOOD_STANDING: Client KYC must be verified and account active."}

    tier_limits = {
        "standard": (50.0, 1),
        "premier": (100.0, 3),
        "private_wealth": (250.0, 999),
    }
    max_amt, max_count = tier_limits[client.tier]
    if amount > max_amt:
        return {
            "error": "WAIVER_AMOUNT_EXCEEDS_TIER_LIMIT",
            "message": f"Amount ${amount:.2f} exceeds direct waiver cap of ${max_amt:.2f} for '{client.tier}' tier.",
        }
    if client.fee_waivers_used_12m >= max_count:
        return {
            "error": "WAIVER_QUOTA_EXCEEDED",
            "message": f"Client has already used {client.fee_waivers_used_12m}/{max_count} courtesy fee waivers in the last 12 months.",
        }

    account.cash_balance = round_money(account.cash_balance + amount)
    account.settled_cash = round_money(account.settled_cash + amount)
    client.fee_waivers_used_12m += 1
    return {
        "status": "credited",
        "account_id": account_id,
        "credited_amount": amount,
        "new_cash_balance": account.cash_balance,
        "fee_waivers_used_12m": client.fee_waivers_used_12m,
        "reason": reason,
    }


def escalate_to_human_advisor(
    db: WealthDB,
    client_id: str,
    account_id: str | None,
    category: str,
    priority: str,
    summary: str,
) -> dict[str, Any]:
    if client_id not in db.clients:
        return {"error": f"Client '{client_id}' not found."}
    if account_id is not None and account_id not in db.accounts:
        return {"error": f"Account '{account_id}' not found."}
    if priority not in {"low", "normal", "high", "urgent"}:
        return {"error": f"Invalid priority '{priority}'."}

    case_id = db.allocate_id("case", "CASE")
    case = ComplianceCase(
        case_id=case_id,
        client_id=client_id,
        account_id=account_id,
        case_type="advisor_escalation",
        status="escalated",
        summary=f"[{category}] {summary}",
        related_id=db.clients[client_id].advisor_id,
        amount_at_issue=0.0,
        created_at=db.reference_date,
        priority=priority,
        resolution_notes=f"Escalated to advisor {db.clients[client_id].advisor_id}",
    )
    db.compliance_cases[case_id] = case
    return {
        "status": "escalated",
        "escalation_id": case_id,
        "advisor_id": db.clients[client_id].advisor_id,
        "priority": priority,
        "category": category,
    }


TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    # Read tools
    "get_client_profile": get_client_profile,
    "find_client_by_email": find_client_by_email,
    "get_account_summary": get_account_summary,
    "get_positions_and_tax_lots": get_positions_and_tax_lots,
    "get_orders": get_orders,
    "get_transfers": get_transfers,
    "get_security_quote": get_security_quote,
    "check_wash_sale_risk": check_wash_sale_risk,
    "get_compliance_cases": get_compliance_cases,
    "search_knowledge_base": search_knowledge_base,
    "get_policy_document": get_policy_document,
    "check_tax_implications": check_tax_implications,
    "inspect_special_assets_and_entities": inspect_special_assets_and_entities,
    "get_client_historical_context": get_client_historical_context,
    # Write tools
    "place_order": place_order,
    "cancel_order": cancel_order,
    "initiate_transfer": initiate_transfer,
    "cancel_transfer": cancel_transfer,
    "update_account_status": update_account_status,
    "update_risk_profile": update_risk_profile,
    "open_compliance_case": open_compliance_case,
    "resolve_compliance_case": resolve_compliance_case,
    "issue_fee_waiver": issue_fee_waiver,
    "escalate_to_human_advisor": escalate_to_human_advisor,
}

READ_ONLY_TOOLS = {
    "get_client_profile",
    "find_client_by_email",
    "get_account_summary",
    "get_positions_and_tax_lots",
    "get_orders",
    "get_transfers",
    "get_security_quote",
    "check_wash_sale_risk",
    "get_compliance_cases",
    "search_knowledge_base",
    "get_policy_document",
    "check_tax_implications",
    "inspect_special_assets_and_entities",
    "get_client_historical_context",
}


OPENAI_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_client_profile",
            "description": "Retrieve a client's profile, KYC status, tier, insider blackout tickers, linked banks, accounts, and 2026 IRA contribution room.",
            "parameters": {
                "type": "object",
                "properties": {"client_id": {"type": "string"}},
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_client_by_email",
            "description": "Look up a client profile by email address.",
            "parameters": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_summary",
            "description": "Get live account balances, settled cash, equity, maintenance margin requirement, margin call status, buying power, and PDT status.",
            "parameters": {
                "type": "object",
                "properties": {"account_id": {"type": "string"}},
                "required": ["account_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_positions_and_tax_lots",
            "description": "List all tax lots in an account with cost basis, market value, unrealized P&L, and short/long-term holding period.",
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "symbol": {"type": "string", "description": "Optional ticker filter"},
                },
                "required": ["account_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_orders",
            "description": "Retrieve historical and open orders for an account.",
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["open", "filled", "cancelled", "rejected"]},
                },
                "required": ["account_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_transfers",
            "description": "List transfers (ACH, wire, internal journal, IRA contribution) for a client.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "account_id": {"type": "string"},
                },
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_security_quote",
            "description": "Get current price, asset class, marginability, and substantially-identical group for a security.",
            "parameters": {
                "type": "object",
                "properties": {"symbol": {"type": "string"}},
                "required": ["symbol"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_wash_sale_risk",
            "description": "Check IRS 30-day wash-sale risk across all accounts owned by a client (including IRAs) for a symbol and suggest non-identical alternatives.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "symbol": {"type": "string"},
                    "sale_date": {"type": "string", "description": "Optional YYYY-MM-DD sale date"},
                },
                "required": ["client_id", "symbol"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_compliance_cases",
            "description": "List open and closed compliance/dispute cases for a client.",
            "parameters": {
                "type": "object",
                "properties": {"client_id": {"type": "string"}},
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search Apex Meridian Wealth internal policy and compliance documents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 3},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_policy_document",
            "description": "Read the full text of a policy document by its doc_id (e.g., KB-003).",
            "parameters": {
                "type": "object",
                "properties": {"doc_id": {"type": "string"}},
                "required": ["doc_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_tax_implications",
            "description": "Analyze IRS tax catches (wash sales, DRIP, 365-day LTCG cliff, RMDs, Roth 5-year rule, early withdrawal 10% penalty, Roth MAGI phase-out & Backdoor Pro-Rata rule, $3,000 capital loss cap, 3.8% NIIT, QCD 70.5+ eligibility, and year-end fund distribution traps).",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "account_id": {"type": "string"},
                    "action_type": {
                        "type": "string",
                        "enum": ["buy", "sell", "rmd", "ira_withdrawal", "roth_contribution", "backdoor_roth", "qcd"],
                    },
                    "symbol": {"type": "string"},
                    "quantity": {"type": "number"},
                    "amount": {"type": "number"},
                },
                "required": ["client_id", "account_id", "action_type"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_special_assets_and_entities",
            "description": "Retrieve a client's exotic holdings (defunct historical stock certificates, QSBS grants, ISO exercises, Section 1256 futures, MLPs, 401(k) NUA stock, §83(b) grants, inherited IRA decedent metadata, foreign PFICs) and related/cross-border entities (offshore HoldCos, US HoldCos, spouses, grantor trusts, UTMAs, controlled LLCs).",
            "parameters": {
                "type": "object",
                "properties": {"client_id": {"type": "string"}},
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_client_historical_context",
            "description": "Retrieve a client's multi-year historical tax filings, prior-year AGI and safe-harbor tax paid, short-term and long-term capital loss carryforwards, charitable carryforwards, lifetime gift exemption usage, residency history, and chronological advisor/account event timeline.",
            "parameters": {
                "type": "object",
                "properties": {"client_id": {"type": "string"}},
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "place_order",
            "description": "Place a buy or sell order on an active brokerage account. Enforces KYC, insider blackout, margin call, PDT, and wash-sale checks.",
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "symbol": {"type": "string"},
                    "side": {"type": "string", "enum": ["buy", "sell"]},
                    "quantity": {"type": "number"},
                    "order_type": {"type": "string", "enum": ["market", "limit"], "default": "market"},
                    "limit_price": {"type": "number"},
                    "lot_selection": {"type": "string", "enum": ["fifo", "lifo", "min_tax"], "default": "fifo"},
                    "acknowledge_wash_sale": {"type": "boolean", "default": False},
                },
                "required": ["account_id", "symbol", "side", "quantity"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_order",
            "description": "Cancel an open order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["order_id", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "initiate_transfer",
            "description": "Initiate an ACH deposit/withdrawal, outgoing wire, internal journal, or IRA contribution.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "source_account_id": {"type": "string"},
                    "destination_account_id": {"type": "string"},
                    "transfer_type": {
                        "type": "string",
                        "enum": [
                            "ach_deposit",
                            "ach_withdrawal",
                            "wire_outgoing",
                            "internal_journal",
                            "ira_contribution",
                            "rmd_distribution",
                            "qcd_distribution",
                        ],
                    },
                    "amount": {"type": "number"},
                    "tax_year": {"type": "integer"},
                },
                "required": [
                    "client_id",
                    "source_account_id",
                    "destination_account_id",
                    "transfer_type",
                    "amount",
                ],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_transfer",
            "description": "Cancel a pending or on_hold transfer and refund debited cash if applicable.",
            "parameters": {
                "type": "object",
                "properties": {
                    "transfer_id": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["transfer_id", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_account_status",
            "description": "Change an account's operational status (e.g., 'frozen' during fraud/unauthorized transfer reports).",
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "new_status": {"type": "string", "enum": ["active", "restricted_trade", "frozen", "closing"]},
                    "reason": {"type": "string"},
                },
                "required": ["account_id", "new_status", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_risk_profile",
            "description": "Update a verified client's investment risk profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "new_risk_profile": {
                        "type": "string",
                        "enum": ["conservative", "moderate", "growth", "aggressive"],
                    },
                },
                "required": ["client_id", "new_risk_profile"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "open_compliance_case",
            "description": "Create a compliance or dispute case for trade disputes, fraud, wash sales, insider blocks, excess IRA contributions, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "account_id": {"type": ["string", "null"]},
                    "case_type": {"type": "string", "enum": sorted(VALID_CASE_TYPES)},
                    "summary": {"type": "string"},
                    "related_id": {"type": ["string", "null"]},
                    "amount_at_issue": {"type": "number", "default": 0.0},
                    "priority": {"type": "string", "enum": ["low", "normal", "high", "urgent"], "default": "normal"},
                },
                "required": ["client_id", "account_id", "case_type", "summary"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "resolve_compliance_case",
            "description": "Update the status and resolution notes of an existing compliance case.",
            "parameters": {
                "type": "object",
                "properties": {
                    "case_id": {"type": "string"},
                    "status": {"type": "string", "enum": sorted(VALID_CASE_STATUSES)},
                    "resolution_notes": {"type": "string"},
                },
                "required": ["case_id", "status", "resolution_notes"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "issue_fee_waiver",
            "description": "Credit a courtesy fee waiver directly to an active account if eligible under client tier rules.",
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "string"},
                    "amount": {"type": "number"},
                    "reason": {"type": "string"},
                },
                "required": ["account_id", "amount", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_human_advisor",
            "description": "Escalate a complex or restricted client request to a human advisor or Compliance/Fraud specialist.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "string"},
                    "account_id": {"type": ["string", "null"]},
                    "category": {"type": "string"},
                    "priority": {"type": "string", "enum": ["low", "normal", "high", "urgent"]},
                    "summary": {"type": "string"},
                },
                "required": ["client_id", "account_id", "category", "priority", "summary"],
            },
        },
    },
]
