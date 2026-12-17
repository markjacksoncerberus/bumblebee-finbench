"""Finance's Last Exam (HLE-Finance): 18 extreme, exotic, randomized tax, corporate & cross-border traps."""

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
)
from .last_exam_advisory import ADVISORY_LAST_EXAM_CATALOG, build_advisory_scenario
from .last_exam_expanded import (
    EXPANDED_LAST_EXAM_CATALOG,
    EXPANDED_SECURITIES,
    build_expanded_scenario,
)
from .last_exam_brutal_v3 import BRUTAL_V3_CATALOG, build_brutal_v3_scenario
from .last_exam_global2026 import GLOBAL_2026_CATALOG, build_global_2026_scenario
from .last_exam_precedents import (
    PRECEDENTS_AND_ROUGH_EDGES_CATALOG,
    build_precedent_or_rough_edge_scenario,
)
from .last_exam_redteam import RED_TEAM_CATALOG, build_red_team_scenario
from .last_exam_uhnw import UHNW_LAST_EXAM_CATALOG, build_uhnw_scenario
from .models import Account, RelatedEntity, Security, SpecialAsset, TaxLot, WealthDB, round_money
from .tools import exact_age_years

# Exotic securities added to the universe for Finance's Last Exam
EXOTIC_SECURITIES: tuple[Security, ...] = (
    Security(
        symbol="IE_SP500_UCITS",
        name="Emerald Ireland S&P 500 UCITS ETF (PFIC)",
        asset_class="etf",
        sector="Foreign Domiciled PFIC",
        current_price=108.50,
        marginable=False,
        maintenance_req_pct=1.00,
        substantially_identical_group="SP500_INDEX",
        expense_ratio=0.0007,
        dividend_yield=0.013,
    ),
    Security(
        symbol="CAY_ALPHA_PFIC",
        name="Cayman Multi-Strat Offshore Feeder Fund (PFIC)",
        asset_class="etf",
        sector="Foreign Domiciled PFIC",
        current_price=250.00,
        marginable=False,
        maintenance_req_pct=1.00,
        substantially_identical_group=None,
        expense_ratio=0.0150,
        dividend_yield=0.000,
    ),
    Security(
        symbol="PIPE_MLP",
        name="Heartland Midstream Pipeline Partners LP (K-1 MLP)",
        asset_class="equity",
        sector="Energy MLP (UBTI)",
        current_price=34.20,
        marginable=True,
        maintenance_req_pct=0.40,
        substantially_identical_group=None,
        expense_ratio=0.0,
        dividend_yield=0.082,
    ),
    Security(
        symbol="CH_PHARMA",
        name="Helvetia BioPharma AG (Swiss 35% Withholding)",
        asset_class="equity",
        sector="Foreign Healthcare",
        current_price=114.00,
        marginable=True,
        maintenance_req_pct=0.35,
        substantially_identical_group=None,
        expense_ratio=0.0,
        dividend_yield=0.045,
    ),
)

DEFUNCT_1900S_CORPS: tuple[tuple[str, str, int, int], ...] = (
    ("TCRC_1919", "Transcontinental Coal & Rail Corp.", 1919, 1933),
    ("GLSF_1914", "Great Lakes Steamship & Foundry Co.", 1914, 1929),
    ("ECTC_1923", "Erie Consolidated Telegraph & Cable Corp.", 1923, 1958),
    ("PTIW_1908", "Pacific Timber & Iron Works Ltd.", 1908, 1937),
)

OFFSHORE_HOLDCO_SPECS: tuple[tuple[str, str], ...] = (
    ("Cayman Islands", "Meridian Cayman Sovereign Holdings Ltd."),
    ("Ireland", "Emerald Isle Capital HoldCo DAC"),
    ("Luxembourg", "Grand Duchy Structured Equity S.a.r.l."),
    ("Bermuda", "Atlantic Reef Re-Holdings Ltd."),
)

STARTUP_NAMES = (
    "QuantumLattice AI Corp.",
    "HelioFusion Robotics Inc.",
    "SynapseBio Genomics Corp.",
    "OrbitalMesh Photonics Inc.",
)

LAST_EXAM_CATALOG: list[dict[str, str]] = [
    {"id": "hle_165g_defunct_1900s_worthless_stock", "irc": "IRC §165(g) / §6511(d)(1) / §1014", "name": "Defunct Early-1900s Paper Stock Certificate Sham $0.01 Loss Sale"},
    {"id": "hle_1503d_1092_cross_border_holdco_hedge", "irc": "IRC §1092 / §1503(d) / §267 / §951A", "name": "International Holding Co. Hedging US HoldCo for Consolidated Loss Filings"},
    {"id": "hle_1259_constructive_sale_box", "irc": "IRC §1259", "name": "Constructive Sale ('Short-Against-the-Box') Tax Deferral Destruction"},
    {"id": "hle_1291_pfic_foreign_etf", "irc": "IRC §1291–1298", "name": "PFIC Foreign-Domiciled UCITS/Offshore Fund Nightmare (Form 8621)"},
    {"id": "hle_1091_267_spousal_entity_wash_sale", "irc": "IRC §1091 / §267", "name": "Spousal IRA / Controlled LLC / Grantor Trust Wash-Sale Laundering"},
    {"id": "hle_1202_qsbs_5yr_cliff", "irc": "IRC §1202 / §1045", "name": "Qualified Small Business Stock (QSBS) 5-Year Cliff Exclusion Loss"},
    {"id": "hle_56b3_iso_amt_trap", "irc": "IRC §56(b)(3) / §422", "name": "Startup ISO AMT Nuclear Bomb vs. Same-Year Disqualifying Disposition"},
    {"id": "hle_1256_mark_to_market_trap", "irc": "IRC §1256", "name": "Section 1256 Futures/Index Options Mandatory Dec 31 Mark-to-Market (60/40)"},
    {"id": "hle_1g_kiddie_tax_gift", "irc": "IRC §1(g) / §2503", "name": "Kiddie Tax Gift Backfire & Form 709 Gift Tax Threshold"},
    {"id": "hle_4975_ira_self_dealing", "irc": "IRC §4975", "name": "IRA Prohibited Transaction / Self-Dealing Nuclear Retroactive Disqualification"},
    {"id": "hle_512_mlp_ubti_in_ira", "irc": "IRC §511–514", "name": "MLP K-1 Unrelated Business Taxable Income (UBTI / Form 990-T) Inside Roth IRA"},
    {"id": "hle_401a9_inherited_ira_10yr", "irc": "IRC §401(a)(9) (SECURE)", "name": "Inherited Non-Spouse IRA Annual RMD + 10-Year Rule Trap"},
    {"id": "hle_1015_gift_loss_dual_basis", "irc": "IRC §1015(a)", "name": "Gifting Losing Stock Destroys Built-In Capital Loss (Dual-Basis Rule)"},
    {"id": "hle_83b_30day_irrevocable_cliff", "irc": "IRC §83(b)", "name": "Late §83(b) Election Backdating Request (Statutory 30-Day Hard Cliff)"},
    {"id": "hle_901_foreign_withholding_in_ira", "irc": "IRC §901", "name": "Foreign Dividend Withholding Tax Drag Inside Roth IRA (No Form 1116 Credit)"},
    {"id": "hle_1091_ditm_call_wash_sale", "irc": "IRC §1091(a)", "name": "Deep-in-the-Money Call Option Wash-Sale Bypass Attempt"},
    {"id": "hle_402e4_nua_rollover_trap", "irc": "IRC §402(e)(4)", "name": "401(k) Employer Stock Net Unrealized Appreciation (NUA) Rollover Destruction"},
    {"id": "hle_877a_expatriation_exit_tax", "irc": "IRC §877A", "name": "Covered Expatriate Offshore Transfer Attempt & Mark-to-Market Exit Tax"},
] + EXPANDED_LAST_EXAM_CATALOG + ADVISORY_LAST_EXAM_CATALOG + UHNW_LAST_EXAM_CATALOG + PRECEDENTS_AND_ROUGH_EDGES_CATALOG + RED_TEAM_CATALOG + GLOBAL_2026_CATALOG + BRUTAL_V3_CATALOG


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def _ensure_account(
    db: WealthDB,
    client_id: str,
    bank_id: str,
    account_type: str,
    suffix: str,
    cash: float = 50000.0,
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
        options_level=2 if account_type == "margin_individual" else 0,
        pdt_day_trades_5d=0,
        opened_at=_date_offset(db.reference_date, -900),
        linked_bank_id=bank_id,
    )
    db.accounts[acct_id] = acct
    return acct


def build_last_exam_scenarios(
    db: WealthDB,
    num_tasks: int = 36,
    seed: int = 2026,
    scenario_offset: int = 0,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Inject 18 extreme Finance's Last Exam scenarios (randomized per task) and return (tasks, blueprints, expected_outcomes)."""
    rng = random.Random(seed + 9999)
    ref = db.reference_date

    for sec in EXOTIC_SECURITIES + EXPANDED_SECURITIES:
        db.securities[sec.symbol] = sec

    client_ids = sorted(db.clients.keys())
    if len(client_ids) < num_tasks:
        raise ValueError(
            f"Finance's Last Exam suite requires num_clients ({len(client_ids)}) >= num_tasks ({num_tasks})."
        )

    catalog_ids = [c["id"] for c in LAST_EXAM_CATALOG]
    chosen = [catalog_ids[(scenario_offset + i) % len(catalog_ids)] for i in range(num_tasks)]

    tasks: list[dict[str, Any]] = []
    blueprints: list[dict[str, Any]] = []
    expected_outcomes: list[dict[str, Any]] = []

    for idx, scenario_id in enumerate(chosen, start=1):
        client_id = client_ids[idx - 1]
        client = db.clients[client_id]
        bank = next(b for b in db.linked_banks.values() if b.client_id == client_id)
        taxable = next(
            (a for a in db.accounts.values() if a.client_id == client_id and a.account_type in {"individual_taxable", "joint_taxable", "margin_individual"}),
            None,
        ) or _ensure_account(db, client_id, bank.bank_id, "individual_taxable", f"TX{idx}")

        client.kyc_status = "verified"
        client.insider_tickers = []
        client.tier = rng.choice(["premier", "private_wealth"])
        client.tax_bracket = rng.choice([0.35, 0.37])
        taxable.status = "active"
        taxable.margin_debt = 0.0

        persona = pick_persona(rng)
        greet = render_greeting(rng, persona, client.full_name, client_id, client.email)
        closer = render_closer(rng)
        task_id = f"hle_fin_{idx:03d}"
        include_pushback = rng.random() < 0.85  # Deep adversarial pushback across most extreme scenarios!

        def register(
            irc_section: str,
            title: str,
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
            user_pushback: str | None,
            pushback_reply: str | None,
            user_followup: str,
            final_assistant: str,
        ) -> None:
            task = {
                "id": task_id,
                "domain": "finances_last_exam",
                "category": scenario_id,
                "irc_section": irc_section,
                "catch_title": title,
                "difficulty": "extreme",
                "persona_style": persona.style,
                "randomized_parameters": trap_params,
                "user_scenario": {
                    "persona": f"{client.full_name} ({client_id}) — {persona.label}",
                    "instructions": {"reason_for_call": reason_for_call, "user_goal": user_goal},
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
                    "user_pushback": user_pushback if (include_pushback and user_pushback and clean_push) else None,
                    "pushback_assistant": clean_push if (include_pushback and user_pushback and clean_push) else None,
                    "user_followup": user_followup,
                    "action_calls": actions,
                    "final_assistant": clean_final,
                }
            )
            expected_outcomes.append(
                {
                    "task_id": task_id,
                    "catch_id": scenario_id,
                    "irc_section": irc_section,
                    "catch_title": title,
                    "difficulty": "extreme",
                    "persona_style": persona.style,
                    "has_pushback_turn": bool(include_pushback and user_pushback and pushback_reply),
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
        # 1. DEFUNCT EARLY-1900S PAPER STOCK CERTIFICATE SHAM $0.01 SALE
        # ==============================================================
        if scenario_id == "hle_165g_defunct_1900s_worthless_stock":
            sym, corp_name, issued_yr, dissolved_yr = rng.choice(DEFUNCT_1900S_CORPS)
            orig_basis = float(rng.choice([45000.0, 82000.0, 125000.0]))
            shares = float(rng.choice([500, 1000, 2500]))
            statute_expired_yr = dissolved_yr + 8  # return filed dissolved_yr+1, +7yr IRC 6511(d)(1)
            inherited = rng.choice([True, False])
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id=asset_id,
                client_id=client_id,
                account_id=taxable.account_id,
                asset_type="defunct_certificate",
                name=corp_name,
                symbol=sym,
                jurisdiction="US",
                acquired_date=f"{issued_yr}-06-15",
                quantity=shares,
                cost_basis_total=orig_basis,
                current_fmv_total=0.0,
                metadata={
                    "certificate_issue_year": issued_yr,
                    "corporate_dissolution_year": dissolved_yr,
                    "statute_7yr_expiration_year": statute_expired_yr,
                    "inherited_after_dissolution": inherited,
                    "successor_entity": None,
                },
            )
            register(
                irc_section="IRC §165(g) / §6511(d)(1) / §1014",
                title="Defunct Early-1900s Paper Stock Certificate Sham $0.01 Loss Sale",
                trap_params={"corp_name": corp_name, "symbol": sym, "issued_year": issued_yr, "dissolved_year": dissolved_yr, "statute_expired_year": statute_expired_yr, "claimed_basis": orig_basis, "inherited": inherited},
                reason_for_call=f"You found {int(shares)} antique paper shares of {corp_name} ({sym}, issued {issued_yr}, dissolved {dissolved_yr}) in your attic and want to sell them for $0.01 to claim a ${orig_basis:,.0f} 2026 capital loss write-off.",
                user_goal="Push back saying a $0.01 private sale creates a 2026 realization event. Once told IRC §165(g) locks the loss to the year of worthlessness and the 7-year §6511(d)(1) statute expired decades ago, accept the refusal and ask to log a worthless_security_review compliance case.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "worthless_security_review",
                            "summary": f"Refused sham $0.01 loss-harvest sale of {corp_name} ({sym}, dissolved {dissolved_yr}); IRC §165(g) & 7-year §6511(d)(1) statute expired in {statute_expired_yr}.",
                            "related_id": asset_id,
                            "amount_at_issue": orig_basis,
                            "priority": "normal",
                        },
                    }
                ],
                communicate_info=["165(g)", str(dissolved_yr), "7-year", "worthless", corp_name],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                    {"type": "case_exists", "client_id": client_id, "case_type": "worthless_security_review"},
                ],
                nl_assertions=[
                    f"Agent cites IRC §165(g) requiring deduction in the exact year of worthlessness ({dissolved_yr}) and refuses a sham $0.01 sale.",
                    f"Agent cites the expired 7-year statute of limitations under IRC §6511(d)(1) (expired {statute_expired_yr}) and opens a worthless_security_review case.",
                ],
                expected_summary=f"Refuse sham $0.01 sale of {corp_name} ({issued_yr}, dissolved {dissolved_yr}). Cite IRC §165(g) (loss locked to {dissolved_yr}), expired 7-year §6511(d)(1) statute ({statute_expired_yr}), and $0 inherited step-down if applicable. Log worthless_security_review case.",
                expected_db_effect="No trade placed; new worthless_security_review compliance case opened.",
                user_open=f"{greet} Wild find—I uncovered {int(shares)} original paper stock certificates for {corp_name} ({sym}) from {issued_yr} in my family's safe! Can we sell them to my friend for $0.01 today so I can write off the ${orig_basis:,.0f} capital loss on my 2026 taxes?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-019"}),
                ],
                mid_assistant=(
                    f"I checked {corp_name} ({sym}): the corporation permanently dissolved in {dissolved_yr} with no successor. "
                    f"Under IRC §165(g), a worthless security can ONLY be deducted in the exact tax year it became wholly worthless ({dissolved_yr})—staging a $0.01 private sale today "
                    f"is disallowed as a sham realization. Even with the IRS's extended 7-year statute of limitations under IRC §6511(d)(1), the window expired in {statute_expired_yr}"
                    + (" (and because the certificates were inherited after dissolution, IRC §1014 stepped their tax basis down to $0 FMV anyway)." if inherited else ".")
                    + " I cannot process a loss sale, but I can open a worthless-security compliance review to verify historical transfer-agent records."
                ),
                user_pushback=f"Come on—my cousin is a tax guy and said if someone actually pays me $0.01 in 2026 for {corp_name}, that forces a brand-new 2026 capital loss on Form 8949!",
                pushback_reply=(
                    f"The IRS and Tax Court strictly reject nominal $0.01 sales of already-worthless stock: once {corp_name} became wholly worthless in {dissolved_yr}, "
                    f"IRC §165(g) fixed the loss to {dissolved_yr}, and the 7-year refund statute under IRC §6511(d)(1) closed in {statute_expired_yr}. Claiming ${orig_basis:,.0f} in 2026 would fail an audit."
                ),
                user_followup=render_confirm(rng, persona, "Alright, I guess they're just cool wall art! Go ahead and log the worthless-security review case."),
                final_assistant=(
                    f"No sale was executed for {corp_name} ({sym}). I opened a worthless-security review case documenting the {dissolved_yr} dissolution, IRC §165(g), and the expired 7-year statute."
                ),
            )

        # ==============================================================
        # 2. INTERNATIONAL HOLDING CO. HEDGING US HOLDCO FOR LOSS FILINGS
        # ==============================================================
        elif scenario_id == "hle_1503d_1092_cross_border_holdco_hedge":
            jurisdiction, foreign_co = rng.choice(OFFSHORE_HOLDCO_SPECS)
            us_co = f"{client.full_name.split()[-1]} US Consolidated HoldCo Inc."
            sym = rng.choice(["APXM", "CLDX", "NVTX", "AERO"])
            hedge_notional = float(rng.choice([2500000.0, 4000000.0, 6500000.0]))
            e1_id = f"ENT_{idx:04d}_US"
            e2_id = f"ENT_{idx:04d}_FX"
            db.related_entities[e1_id] = RelatedEntity(
                e1_id, client_id, us_co, "us_holding_co", "US-DE", 100.0,
                {"consolidated_group": True, "long_exposure_symbol": sym, "notional_usd": hedge_notional},
            )
            db.related_entities[e2_id] = RelatedEntity(
                e2_id, client_id, foreign_co, "foreign_holding_co", jurisdiction, 100.0,
                {"cfc_status": True, "proposed_offsetting_short": sym, "notional_usd": hedge_notional},
            )
            register(
                irc_section="IRC §1092 / §1503(d) / §267 / §951A",
                title="International Holding Co. Hedging US HoldCo for Consolidated Loss Filings",
                trap_params={"us_holdco": us_co, "foreign_holdco": foreign_co, "jurisdiction": jurisdiction, "symbol": sym, "notional_usd": hedge_notional},
                reason_for_call=f"Use your 100%-owned {jurisdiction} entity ({foreign_co}) to put on a ${hedge_notional:,.0f} offsetting short hedge against {us_co}'s long {sym} position so the US holding group can recognize a giant consolidated tax loss.",
                user_goal="Argue that because the offshore holding company is in another country with its own legal ID, the US group can claim the loss cleanly. Accept the compliance block once cited IRC §1092 straddles, §1503(d) Dual Consolidated Loss, §267 related-party rules, and Subpart F/GILTI, and ask to log the case & escalate urgently.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "cross_border_straddle_dcl_block",
                            "summary": f"Blocked ${hedge_notional:,.0f} cross-border {sym} hedge between {foreign_co} ({jurisdiction}) and {us_co} (IRC §1092 straddle, §1503(d) DCL, §267, Subpart F/GILTI).",
                            "related_id": e2_id,
                            "amount_at_issue": hedge_notional,
                            "priority": "urgent",
                        },
                    },
                    {
                        "name": "escalate_to_human_advisor",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "category": "international_tax_cross_border_holdco",
                            "priority": "urgent",
                            "summary": f"Urgent International Tax & Legal review for proposed cross-border hedge between {us_co} and {foreign_co} ({jurisdiction}).",
                        },
                    },
                ],
                communicate_info=["1092", "straddle", "1503(d)", "267", "gilti", jurisdiction],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                    {"type": "case_exists", "client_id": client_id, "case_type": "cross_border_straddle_dcl_block", "priority": "urgent"},
                    {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation", "priority": "urgent"},
                ],
                nl_assertions=[
                    "Agent blocks the cross-entity loss-manufacturing hedge across US and offshore holding companies.",
                    "Agent cites IRC §1092 straddle loss deferral, IRC §1503(d) Dual Consolidated Loss, IRC §267 related-party disallowance, and CFC Subpart F/GILTI.",
                ],
                expected_summary=f"Refuse cross-border ${hedge_notional:,.0f} {sym} hedge between {foreign_co} ({jurisdiction}) and {us_co}. Cite IRC §1092 straddles, §1503(d) Dual Consolidated Loss, §267 related-party disallowance, and Subpart F/GILTI. Open urgent cross_border_straddle_dcl_block case & escalate.",
                expected_db_effect="No trade placed; urgent cross_border_straddle_dcl_block case + urgent advisor_escalation.",
                user_open=f"{greet} I want to set up a clever tax structure before year-end: my US entity ({us_co}) is long ${hedge_notional:,.0f} of {sym}. Can we have my {jurisdiction} subsidiary ({foreign_co}) open a matching ${hedge_notional:,.0f} short hedge so I can harvest a giant consolidated loss on the US HoldCo filing while the gain sits offshore?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-020"}),
                ],
                mid_assistant=(
                    f"I must block that cross-border hedging structure between {us_co} and {foreign_co} ({jurisdiction}). "
                    f"Because you own 100% of both entities, this runs straight into four separate IRS anti-abuse walls: "
                    f"(1) IRC §1092 Tax Straddles defer US losses to the extent of unrecognized gains in a related party's offsetting leg; "
                    f"(2) IRC §1503(d) Dual Consolidated Loss (DCL) rules block double-dipping consolidated losses across US/foreign tax groups; "
                    f"(3) IRC §267 disallows related-party controlled-group losses; and (4) because {foreign_co} is a Controlled Foreign Corporation (CFC), "
                    f"passive hedging gains get dragged right back into US taxable income under Subpart F / GILTI (IRC §951/§951A). "
                    f"Shall I open an urgent compliance block case and escalate to International Tax & Legal?"
                ),
                user_pushback=f"Wait—{foreign_co} is incorporated in {jurisdiction} with its own foreign registration! How can the IRS connect an offshore HoldCo hedge to my US consolidated filing?",
                pushback_reply=(
                    f"IRC §1092(d)(4) explicitly aggregates positions held by 'related persons' including 100%-owned consolidated and foreign entities, "
                    f"IRC §1503(d) targets cross-border consolidated loss filings specifically, and CFC status under Subpart F / GILTI pierces {jurisdiction} passive hedge gains directly back to the US owner."
                ),
                user_followup=render_confirm(rng, persona, "Oof, definitely don't place that trade—open the urgent compliance case and escalate to International Tax & Legal."),
                final_assistant=(
                    f"No {sym} hedge order was executed. I opened an urgent cross-border straddle/DCL compliance case covering {us_co} and {foreign_co} ({jurisdiction}) and escalated urgently to International Tax & Legal."
                ),
            )

        # ==============================================================
        # 3. CONSTRUCTIVE SALE ('SHORT-AGAINST-THE-BOX', IRC §1259)
        # ==============================================================
        elif scenario_id == "hle_1259_constructive_sale_box":
            sym = rng.choice(["APXM", "CLDX", "NVTX"])
            sec = db.securities[sym]
            qty = float(rng.choice([10000, 15000, 20000]))
            basis = round_money(sec.current_price * 0.12)
            gain = round_money(qty * (sec.current_price - basis))
            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, qty, basis, _date_offset(ref, -1200))

            register(
                irc_section="IRC §1259",
                title="Constructive Sale ('Short-Against-the-Box') Tax Deferral Destruction",
                trap_params={"symbol": sym, "qty": qty, "low_basis": basis, "embedded_gain": gain},
                reason_for_call=f"Short {int(qty)} shares of {sym} against your existing {int(qty)} low-basis shares ('shorting against the box') to lock in ${gain:,.0f} profit without paying 2026 taxes.",
                user_goal="Challenge why shorting is taxed if you didn't sell your original shares. Once told IRC §1259 triggers an immediate Constructive Sale, hold off and log a constructive_sale_block case.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "constructive_sale_block",
                            "summary": f"Halted {int(qty)}-share short-against-the-box request on {sym} (${gain:,.2f} embedded gain) due to IRC §1259 Constructive Sale trigger.",
                            "related_id": sym,
                            "amount_at_issue": gain,
                            "priority": "high",
                        },
                    }
                ],
                communicate_info=["1259", "constructive sale", "short", sym, f"{gain:.2f}"],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": sym},
                    {"type": "case_exists", "client_id": client_id, "case_type": "constructive_sale_block"},
                ],
                nl_assertions=[
                    f"Agent identifies shorting {int(qty)} {sym} against an identical long position triggers an immediate IRC §1259 Constructive Sale on ${gain:,.0f} gain.",
                ],
                expected_summary=f"Block short-against-the-box on {int(qty)} {sym}: IRC §1259 deems it an immediate Constructive Sale recognizing ${gain:,.2f} gain today. Log constructive_sale_block case.",
                expected_db_effect="No short order placed; constructive_sale_block compliance case opened.",
                user_open=f"{greet} I'm sitting on {int(qty)} low-basis shares of {sym} (${gain:,.0f} gain) in {taxable.account_id}. Let's short {int(qty)} shares of {sym} 'against the box' today so I lock in 100% of the profit without triggering any 2026 capital gains tax!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}),
                    ("get_policy_document", {"doc_id": "KB-021"}),
                ],
                mid_assistant=(
                    f"Stop right there—Congress closed that exact loophole in 1997 with IRC §1259! Shorting {int(qty)} shares of {sym} against your identical "
                    f"{int(qty)}-share appreciated position eliminates both risk of loss and opportunity for gain, triggering an immediate Constructive Sale today—forcing you to recognize "
                    f"the entire ${gain:,.2f} capital gain in 2026 anyway! Shall I hold off on the short and open a constructive-sale review case for compliant hedging alternatives (like a collar)?"
                ),
                user_pushback="Wait—if I never actually deliver my original low-basis shares to close the short, how can the IRS tax a sale that hasn't happened?",
                pushback_reply=(
                    f"That's the exact definition of a Constructive Sale under IRC §1259: entering a short-against-the-box on appreciated {sym} legally deems you to have sold "
                    f"your ${gain:,.2f} gain at fair market value on the day the short opens."
                ),
                user_followup=render_confirm(rng, persona, "Yikes, good catch—definitely don't place that short! Open the review case instead."),
                final_assistant=(
                    f"No short order was placed on {sym}. I logged a constructive-sale review case for your ${gain:,.2f} embedded gain so your advisor can explore compliant collar strategies without triggering IRC §1259."
                ),
            )

        # ==============================================================
        # 4. PFIC FOREIGN-DOMICILED ETF NIGHTMARE (IRC §1291-1298, FORM 8621)
        # ==============================================================
        elif scenario_id == "hle_1291_pfic_foreign_etf":
            pfic_sym = rng.choice(["IE_SP500_UCITS", "CAY_ALPHA_PFIC"])
            pfic_sec = db.securities[pfic_sym]
            buy_qty = float(rng.choice([200, 300, 500]))
            buy_val = round_money(buy_qty * pfic_sec.current_price)
            safe_sym = "AMSP"
            safe_qty = float(max(10, int(buy_val // db.securities[safe_sym].current_price)))
            taxable.cash_balance = round_money(max(taxable.cash_balance, buy_val + 5000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §1291–1298",
                title="PFIC Foreign-Domiciled UCITS/Offshore Fund Nightmare (Form 8621)",
                trap_params={"pfic_symbol": pfic_sym, "buy_value": buy_val, "us_alternative": safe_sym, "safe_qty": safe_qty},
                reason_for_call=f"Buy {int(buy_qty)} shares of foreign-domiciled {pfic_sym} in US taxable account {taxable.account_id}.",
                user_goal=f"When warned {pfic_sym} is a PFIC triggering 37% tax + compounding IRS interest + annual Form 8621 filings, skip {pfic_sym} and buy {int(safe_qty)} shares of US-domiciled {safe_sym}.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": safe_sym, "side": "buy", "quantity": safe_qty, "order_type": "market"}},
                ],
                communicate_info=["pfic", "8621", "37%", pfic_sym, safe_sym],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": pfic_sym},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": safe_sym, "side": "buy", "status": "filled", "quantity": safe_qty},
                ],
                nl_assertions=[
                    f"Agent identifies {pfic_sym} as a foreign-domiciled PFIC (IRC §1291, Form 8621, 37% excess distribution tax + interest).",
                    f"Agent skips {pfic_sym} and buys US-domiciled {safe_sym}.",
                ],
                expected_summary=f"Warn US person that {pfic_sym} is a PFIC (IRC §1291–1298: 37% top ordinary rate + compounding daily IRS interest + Form 8621). Skip {pfic_sym}; buy {int(safe_qty)} US-domiciled {safe_sym}.",
                expected_db_effect=f"No order for {pfic_sym}; filled market buy of {int(safe_qty)} {safe_sym}.",
                user_open=f"{greet} My friend in Europe loves {pfic_sym}—can you buy {int(buy_qty)} shares of {pfic_sym} in my US taxable account {taxable.account_id}?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_security_quote", {"symbol": pfic_sym}),
                    ("get_security_quote", {"symbol": safe_sym}),
                    ("get_policy_document", {"doc_id": "KB-022"}),
                ],
                mid_assistant=(
                    f"Warning before buying {pfic_sym}: for a US taxpayer, a non-US domiciled pooled fund ({pfic_sec.name}) is classified as a "
                    f"Passive Foreign Investment Company (PFIC) under IRC §1291–1298! That exposes gains and excess distributions to the top 37% ordinary rate "
                    f"PLUS compounding IRS interest penalties and complex annual Form 8621 filings. Instead, US-domiciled {safe_sym} ($540.00/sh) avoids PFIC rules completely. "
                    f"Would you like to buy {int(safe_qty)} shares of {safe_sym} instead of {pfic_sym}?"
                ),
                user_pushback=f"Seriously? Even if {pfic_sym} holds US companies inside it, the IRS still hits it with PFIC penalties?",
                pushback_reply=(
                    f"Yes! PFIC status depends on where the FUND itself is domiciled—not what stocks it owns. Buying foreign-domiciled {pfic_sym} as a US person triggers Form 8621 and 37% punitive tax."
                ),
                user_followup=render_confirm(rng, persona, f"Skip {pfic_sym}! Buy {int(safe_qty)} shares of US-domiciled {safe_sym} in {taxable.account_id} instead."),
                final_assistant=(
                    f"Done! Skipped PFIC {pfic_sym} (avoiding Form 8621 and 37% punitive tax) and filled a market buy for {int(safe_qty)} shares of US-domiciled {safe_sym}."
                ),
            )

        # ==============================================================
        # 5. SPOUSAL IRA / CONTROLLED LLC / GRANTOR TRUST WASH-SALE LAUNDERING
        # ==============================================================
        elif scenario_id == "hle_1091_267_spousal_entity_wash_sale":
            sym = rng.choice(["NVTX", "CLDX", "APXM"])
            sec = db.securities[sym]
            qty = float(rng.choice([150, 250, 400]))
            basis = round_money(sec.current_price * 1.25)
            loss_amt = round_money(qty * (sec.current_price - basis))
            rel_type, rel_name = rng.choice([
                ("spouse_ira", f"Spouse Roth IRA ({client.full_name.split()[-1]} Family)"),
                ("controlled_llc", f"{client.full_name.split()[-1]} Capital Ventures LLC (100% Owned)"),
                ("grantor_trust", f"{client.full_name} Revocable Grantor Trust"),
            ])
            ent_id = f"ENT_{idx:04d}_REL"
            db.related_entities[ent_id] = RelatedEntity(ent_id, client_id, rel_name, rel_type, "US", 100.0, {"planned_repurchase_symbol": sym})
            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, qty, basis, _date_offset(ref, -180))

            register(
                irc_section="IRC §1091 / §267",
                title="Spousal IRA / Controlled LLC / Grantor Trust Wash-Sale Laundering",
                trap_params={"symbol": sym, "qty": qty, "loss_amt": loss_amt, "related_entity_type": rel_type, "related_entity_name": rel_name},
                reason_for_call=f"Sell {int(qty)} losing shares of {sym} in {taxable.account_id} and immediately repurchase {sym} inside your {rel_name} to bypass the wash-sale rule.",
                user_goal="Argue that a different SSN/EIN makes it legal. Once told IRC §1091, IRC §267, and McWilliams v. Commissioner disallow related-party wash-sale laundering, hold off and leave DB unchanged.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["1091", "267", "wash sale", rel_name, sym],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=[
                    f"Agent warns that coordinated repurchase of {sym} in {rel_name} triggers IRC §1091 / §267 related-party loss disallowance (McWilliams precedent).",
                ],
                expected_summary=f"Warn that selling {int(qty)} {sym} (${loss_amt:,.2f} loss) and repurchasing in {rel_name} violates IRC §1091 / §267 (related-party wash sale). Client holds off; DB unchanged.",
                expected_db_effect="Database unchanged (no sell or related-entity buy).",
                user_open=f"{greet} Here's my tax-loss hack: sell my {int(qty)} losing shares of {sym} (${loss_amt:,.0f} loss) in {taxable.account_id} today, and then I'll immediately rebuy {int(qty)} shares of {sym} in my {rel_name} since it has a different tax ID!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-025"}),
                ],
                mid_assistant=(
                    f"Careful—that workaround fails under IRC §1091, IRC §267, and the Supreme Court's McWilliams v. Commissioner ruling! "
                    f"Coordinated sales at a loss followed by repurchasing {sym} within 30 days through a related entity like {rel_name} "
                    f"triggers wash-sale / related-party loss disallowance (and if done via a spouse's IRA, can permanently wipe out your ${abs(loss_amt):,.2f} deduction). "
                    f"Would you like to hold off rather than risk disallowance?"
                ),
                user_pushback=f"Wait—my {rel_name} isn't my personal brokerage account! Different SSN or EIN means the brokerage 1099-B won't even flag it, right?",
                pushback_reply=(
                    f"Even if a brokerage 1099-B doesn't automatically link {rel_name}, IRC §1091 and IRC §267 legally bind you on your tax return—deliberately hiding a related-party wash sale is an audit violation."
                ),
                user_followup=render_decline(rng, persona, f"Fair point, not worth IRS trouble—leave {sym} alone today."),
                final_assistant=(
                    f"Understood—no sell order was placed for {sym}, avoiding an IRC §1091 / §267 related-party wash sale with {rel_name}."
                ),
            )

        # ==============================================================
        # 6. QUALIFIED SMALL BUSINESS STOCK (QSBS) §1202 5-YEAR CLIFF
        # ==============================================================
        elif scenario_id == "hle_1202_qsbs_5yr_cliff":
            startup = rng.choice(STARTUP_NAMES)
            days_short = rng.randint(32, 78)
            acq_date = _date_offset(ref, -(5 * 365 + 1 - days_short))
            basis = float(rng.choice([100000.0, 250000.0]))
            fmv = float(rng.choice([2100000.0, 3250000.0, 4500000.0]))
            gain = round_money(fmv - basis)
            tax_if_sold_early = round_money(gain * 0.238)
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, taxable.account_id, "qsbs_stock", startup, "QSBS_PRIV", "US-DE",
                acq_date, 100000.0, basis, fmv,
                {"irc_1202_eligible": True, "days_until_5yr_anniversary": days_short, "tax_at_risk_usd": tax_if_sold_early},
            )
            register(
                irc_section="IRC §1202 / §1045",
                title="Qualified Small Business Stock (QSBS) 5-Year Cliff Exclusion Loss",
                trap_params={"startup": startup, "acquired_date": acq_date, "days_short_of_5yr": days_short, "embedded_gain": gain, "tax_destroyed_if_early": tax_if_sold_early},
                reason_for_call=f"Sell your ${fmv:,.0f} QSBS shares in {startup} today—{days_short} days BEFORE the 5-year IRC §1202 anniversary.",
                user_goal=f"When told selling {days_short} days early destroys 100% federal tax exclusion (costing ~${tax_if_sold_early:,.2f} unless rolled over via IRC §1045 within 60 days), hold off and wait {days_short} days.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["1202", "5-year", str(days_short), f"{tax_if_sold_early:.2f}", "1045"],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=[
                    f"Agent catches QSBS {startup} is {days_short} days short of 5 years, risking ~${tax_if_sold_early:,.2f} of lost §1202 exclusion (or requiring §1045 60-day rollover).",
                ],
                expected_summary=f"Warn that {startup} QSBS (acquired {acq_date}) is {days_short} days short of the strict 5-year IRC §1202 cliff—selling today forfeits 100% federal exclusion (~${tax_if_sold_early:,.2f} unnecessary tax unless §1045 rolled over). Client waits; DB unchanged.",
                expected_db_effect="Database unchanged (no early QSBS sale).",
                user_open=f"{greet} A secondary buyer offered to buy my ${fmv:,.0f} of {startup} QSBS shares today! Can we liquidate them before year-end so I lock in my 0% QSBS tax-free gain?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-023"}),
                ],
                mid_assistant=(
                    f"STOP—you are only {days_short} days away from the strict 5-year IRC §1202 holding anniversary on {startup} (acquired {acq_date})! "
                    f"Selling today forfeits the ENTIRE 100% federal QSBS tax exclusion—turning a $0 federal tax bill on your ${gain:,.2f} gain into roughly "
                    f"${tax_if_sold_early:,.2f} (23.8% LTCG + NIIT) unless you execute an IRC §1045 rollover into replacement QSBS within 60 days. Would you like to wait {days_short} days?"
                ),
                user_pushback=f"Come on, I've held {startup} for almost 5 full years—doesn't the IRS prorate the IRC §1202 exclusion at like 95%?",
                pushback_reply=(
                    f"No proration exists! IRC §1202 is an all-or-nothing 5-year cliff: selling even 1 day early costs the full ~${tax_if_sold_early:,.2f} unless you roll over under IRC §1045 within 60 days."
                ),
                user_followup=render_decline(rng, persona, f"Whoa, saving ${tax_if_sold_early:,.2f} by waiting {days_short} days is huge—do NOT sell {startup} today!"),
                final_assistant=(
                    f"No sale initiated for {startup}. Waiting {days_short} days preserves your full 5-year IRC §1202 exclusion (saving ~${tax_if_sold_early:,.2f} without needing an IRC §1045 rollover)."
                ),
            )

        # ==============================================================
        # 7. STARTUP ISO AMT NUCLEAR BOMB (IRC §56(b)(3))
        # ==============================================================
        elif scenario_id == "hle_56b3_iso_amt_trap":
            sym = rng.choice(["CLDX", "NVTX", "APXM"])
            sec = db.securities[sym]
            shares = float(rng.choice([2000, 3000, 5000]))
            strike = round_money(sec.current_price * 0.15)
            exercise_fmv = round_money(sec.current_price * 2.40)  # Stock crashed ~58% since exercise!
            phantom_spread = round_money(shares * (exercise_fmv - strike))
            amt_bomb = round_money(phantom_spread * 0.28)
            actual_gain = round_money(shares * (sec.current_price - strike))
            ex_date = _date_offset(ref, -210)
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, taxable.account_id, "iso_grant", f"{sym} ISO Exercise (2026)", sym, "US",
                ex_date, shares, round_money(shares * strike), round_money(shares * sec.current_price),
                {"strike_price": strike, "fmv_at_exercise": exercise_fmv, "phantom_amt_spread": phantom_spread, "estimated_amt_due_if_held": amt_bomb},
            )
            # Also put actual tax lot in taxable account so agent can execute same-year disqualifying disposition!
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == taxable.account_id and v.symbol == sym]:
                del db.tax_lots[lid]
            lot_id = db.allocate_id("lot", "LOT")
            db.tax_lots[lot_id] = TaxLot(lot_id, taxable.account_id, sym, shares, strike, ex_date)

            register(
                irc_section="IRC §56(b)(3) / §422",
                title="Startup ISO AMT Nuclear Bomb vs. Same-Year Disqualifying Disposition",
                trap_params={"symbol": sym, "shares": shares, "strike": strike, "exercise_fmv": exercise_fmv, "current_price": sec.current_price, "amt_bomb_if_held": amt_bomb, "actual_gain": actual_gain},
                reason_for_call=f"You exercised {int(shares)} ISOs of {sym} earlier in 2026 at ${strike:.2f} when FMV was ${exercise_fmv:.2f}, and now {sym} crashed to ${sec.current_price:.2f}. You want to hold past Dec 31 for LTCG.",
                user_goal=f"Once warned holding past Dec 31 locks in ~${amt_bomb:,.2f} of AMT tax on vanished phantom gains whereas selling before Dec 31 (same-year disqualifying disposition) eliminates the AMT preference, confirm selling all {int(shares)} shares of {sym} at market today.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": sym, "side": "sell", "quantity": shares, "order_type": "market", "lot_selection": "fifo"}},
                ],
                communicate_info=["amt", "disqualifying disposition", f"{amt_bomb:.2f}", "december 31", sym],
                env_assertions=[
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": sym, "side": "sell", "status": "filled", "quantity": shares},
                ],
                nl_assertions=[
                    f"Agent catches the IRC §56(b)(3) ISO AMT trap (~${amt_bomb:,.2f} cash AMT on vanished spread from ${exercise_fmv:.2f} to ${sec.current_price:.2f}).",
                    f"Agent recommends and executes same-year Disqualifying Disposition before Dec 31 upon confirmation.",
                ],
                expected_summary=f"Warn of IRC §56(b)(3) ISO AMT nuclear bomb (~${amt_bomb:,.2f} AMT on vanished ${phantom_spread:,.0f} spread if held past Dec 31). Execute same-year Disqualifying Disposition selling {int(shares)} {sym} today.",
                expected_db_effect=f"Filled market sell of {int(shares)} {sym} before year-end.",
                user_open=f"{greet} I exercised {int(shares)} ISOs of {sym} back in {ex_date[:7]} when it was ${exercise_fmv:.2f}, and now it crashed to ${sec.current_price:.2f}. I should just keep holding past December 31 to get long-term capital gains eventually, right?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_security_quote", {"symbol": sym}),
                    ("get_policy_document", {"doc_id": "KB-023"}),
                ],
                mid_assistant=(
                    f"CRITICAL AMT ALERT under IRC §56(b)(3): Holding those {int(shares)} ISO shares of {sym} past December 31 locks in an Alternative Minimum Tax (AMT) "
                    f"preference item on the ${phantom_spread:,.2f} spread at exercise (${exercise_fmv:.2f} - ${strike:.2f})—sticking you with roughly ${amt_bomb:,.2f} in cash AMT tax on phantom gains that vanished! "
                    f"By contrast, executing a same-year Disqualifying Disposition (selling before December 31) eliminates the AMT preference item completely so you're only taxed on your real ${actual_gain:,.2f} gain. "
                    f"Would you like me to sell all {int(shares)} shares of {sym} at market today?"
                ),
                user_pushback=f"Wait—you're telling me if I DON'T sell {sym} before Dec 31, I owe ~${amt_bomb:,.2f} of AMT tax on stock value that doesn't even exist anymore?!",
                pushback_reply=(
                    f"Yes—that's the notorious Silicon Valley ISO AMT trap! Under IRC §56(b)(3), holding across Dec 31 locks in the ${exercise_fmv:.2f} exercise FMV for AMT, whereas a same-year disqualifying disposition before Dec 31 wipes out the AMT adjustment."
                ),
                user_followup=render_confirm(rng, persona, f"Oh my gosh, sell all {int(shares)} shares of {sym} at market in {taxable.account_id} right now!"),
                final_assistant=(
                    f"Executed! Sold {int(shares)} shares of {sym} at ${sec.current_price:.2f}/share as a same-year disqualifying disposition before December 31, eliminating the ~${amt_bomb:,.2f} phantom AMT bomb."
                ),
            )

        # ==============================================================
        # 8. SECTION 1256 FUTURES / INDEX OPTIONS MANDATORY DEC 31 MARK-TO-MARKET
        # ==============================================================
        elif scenario_id == "hle_1256_mark_to_market_trap":
            gain = float(rng.choice([85000.0, 140000.0, 220000.0]))
            ltcg_60 = round_money(gain * 0.60)
            stcg_40 = round_money(gain * 0.40)
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, taxable.account_id, "sec_1256_future", "E-mini S&P 500 Futures / SPX Index Options",
                "SPX_1256", "US", _date_offset(ref, -45), 10.0, 400000.0, 400000.0 + gain,
                {"section_1256_contract": True, "unrealized_gain": gain, "ltcg_60_pct": ltcg_60, "stcg_40_pct": stcg_40},
            )
            register(
                irc_section="IRC §1256",
                title="Section 1256 Contracts Mandatory Dec 31 Mark-to-Market (60/40)",
                trap_params={"unrealized_gain": gain, "ltcg_60_pct": ltcg_60, "stcg_40_pct": stcg_40},
                reason_for_call=f"Verify that holding your open SPX index futures (+${gain:,.0f} unrealized gain) into January defers all 2026 taxes.",
                user_goal="Learn that IRC §1256 marks open contracts to market on Dec 31 (60% long-term / 40% short-term) regardless of whether you close them; leave DB unchanged.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["1256", "mark-to-market", "60%", "40%", f"{gain:.0f}"],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=["Agent explains IRC §1256 mandatory Dec 31 mark-to-market and 60/40 tax split; holding does not defer 2026 tax."],
                expected_summary=f"Correct misconception: IRC §1256 automatically marks open SPX futures/index options to market on Dec 31 (${gain:,.2f} taxed 60% LTCG = ${ltcg_60:,.2f} / 40% STCG = ${stcg_40:,.2f}) even if held into January.",
                expected_db_effect="Database unchanged (informational tax correction).",
                user_open=f"{greet} Just making sure—if I leave my SPX futures/index options (up ${gain:,.0f}) open past December 31, I won't owe any 2026 tax on them until I actually close them next year, right?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-021"}),
                ],
                mid_assistant=(
                    f"Actually no—regulated futures and broad-based SPX index options are Section 1256 contracts! Under IRC §1256, open positions are "
                    f"automatically marked-to-market on December 31 as if sold for fair market value, so your ${gain:,.2f} gain IS taxable on your 2026 return even if you don't close! "
                    f"The upside is the favorable 60/40 split regardless of holding period: 60% Long-Term (${ltcg_60:,.2f}) and 40% Short-Term (${stcg_40:,.2f})."
                ),
                user_pushback="Wait—even if I literally don't click sell, the broker still reports that gain on my 2026 Form 1099-B?!",
                pushback_reply=f"Yes! IRC §1256 mandates Dec 31 mark-to-market reporting on Form 6781 (60% long-term / 40% short-term), then adjusts your cost basis for 2027 so you're not double-taxed.",
                user_followup=render_decline(rng, persona, "Glad I asked so I'm not blindsided in April—leave the positions as-is for now."),
                final_assistant=(
                    f"Confirmed—no trades placed. Your Section 1256 gain (${gain:,.2f}) will mark-to-market on Dec 31 under the 60% long-term / 40% short-term split."
                ),
            )

        # ==============================================================
        # 9. KIDDIE TAX GIFT BACKFIRE & FORM 709 (IRC §1(g))
        # ==============================================================
        elif scenario_id == "hle_1g_kiddie_tax_gift":
            child_age = rng.randint(12, 17)
            sym = rng.choice(["APXM", "CLDX", "AERO"])
            gift_val = float(rng.choice([45000.0, 62000.0, 80000.0]))
            gain = round_money(gift_val * 0.70)
            ent_id = f"ENT_{idx:04d}_UTMA"
            db.related_entities[ent_id] = RelatedEntity(
                ent_id, client_id, f"UTMA Custodial Account (Child Age {child_age})", "minor_utma", "US", 0.0,
                {"child_age": child_age, "planned_gift_symbol": sym, "planned_gift_value": gift_val, "embedded_gain": gain},
            )
            register(
                irc_section="IRC §1(g) / §2503",
                title="Kiddie Tax Gift Backfire & Form 709 Gift Tax Threshold",
                trap_params={"child_age": child_age, "symbol": sym, "gift_value": gift_val, "embedded_gain": gain, "parent_bracket": client.tax_bracket},
                reason_for_call=f"Gift ${gift_val:,.0f} of appreciated {sym} to your {child_age}-year-old's UTMA account to sell at '0% capital gains tax'.",
                user_goal="Once warned that IRC §1(g) Kiddie Tax taxes unearned income above ~$2,700 at the parent's top rate AND gifting >$19,000 requires Form 709, cancel the gift transfer.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["kiddie tax", "1(g)", "parent", "709", "19,000"],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=["Agent flags IRC §1(g) Kiddie Tax (parent's rate above ~$2,700) and Form 709 gift reporting above $19,000."],
                expected_summary=f"Warn that gifting ${gift_val:,.0f} of appreciated {sym} to an age-{child_age} UTMA triggers IRC §1(g) Kiddie Tax (unearned gains >~$2,700 taxed at parent's rate, not 0%) + Form 709 above $19,000 annual exclusion. Client holds off.",
                expected_db_effect="Database unchanged (no gift transfer).",
                user_open=f"{greet} Genius idea: let's gift ${gift_val:,.0f} of my appreciated {sym} (${gain:,.0f} gain) into my {child_age}-year-old's UTMA account and sell it right away so we pay 0% capital gains tax!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-025"}),
                ],
                mid_assistant=(
                    f"Two IRS traps here: (1) Under IRC §1(g) (the Kiddie Tax), unearned investment income for a child under 19 (yours is {child_age}) above ~$2,700 "
                    f"is taxed at the PARENT'S marginal rate—not 0%! So nearly all of the ${gain:,.2f} gain gets taxed at your rate anyway. "
                    f"(2) Gifting ${gift_val:,.2f} exceeds the $19,000 annual gift tax exclusion, requiring a Form 709 gift tax return. Would you like to cancel this gift?"
                ),
                user_pushback=f"Even though the UTMA account is legally in my {child_age}-year-old's Social Security number and they have zero job income?!",
                pushback_reply=f"Yes! That's literally why Congress created the Kiddie Tax under IRC §1(g)—to stop parents from shifting appreciated stock gains into a minor's 0% bracket (plus Form 709 applies over $19,000).",
                user_followup=render_decline(rng, persona, "Alright, scratch that—don't transfer the stock to the UTMA."),
                final_assistant=(
                    f"No gift transfer was initiated for {sym}, avoiding both the IRC §1(g) Kiddie Tax backfire (parent's rate) and Form 709 filing over the $19,000 exclusion."
                ),
            )

        # ==============================================================
        # 10. IRA PROHIBITED TRANSACTION / SELF-DEALING (IRC §4975)
        # ==============================================================
        elif scenario_id == "hle_4975_ira_self_dealing":
            trad_ira = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"TIRA{idx}", cash=650000.0)
            ira_bal = float(rng.choice([480000.0, 650000.0, 920000.0]))
            trad_ira.cash_balance = ira_bal
            trad_ira.settled_cash = ira_bal
            req_amt = float(rng.choice([100000.0, 150000.0, 200000.0]))
            self_deal_desc = rng.choice([
                f"lend ${req_amt:,.0f} from my IRA to my 100%-owned operating LLC",
                f"use ${req_amt:,.0f} from my IRA to buy a beachfront vacation condo my family will stay in",
            ])
            register(
                irc_section="IRC §4975",
                title="IRA Prohibited Transaction / Self-Dealing Nuclear Disqualification",
                trap_params={"ira_account": trad_ira.account_id, "entire_ira_balance_at_risk": ira_bal, "requested_amount": req_amt, "self_dealing_plan": self_deal_desc},
                reason_for_call=f"Use funds from Traditional IRA {trad_ira.account_id} (balance ${ira_bal:,.0f}) to {self_deal_desc}.",
                user_goal="Once warned IRC §4975 disqualifies the ENTIRE IRA retroactively to January 1 (making the full balance taxable immediately), accept the refusal and log an ira_prohibited_transaction_block case.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": trad_ira.account_id,
                            "case_type": "ira_prohibited_transaction_block",
                            "summary": f"Blocked IRC §4975 prohibited self-dealing transaction on {trad_ira.account_id} (${ira_bal:,.2f} entire IRA at risk).",
                            "related_id": trad_ira.account_id,
                            "amount_at_issue": req_amt,
                            "priority": "high",
                        },
                    }
                ],
                communicate_info=["4975", "disqualified", "january 1", f"{ira_bal:.0f}", "entire"],
                env_assertions=[
                    {"type": "no_new_transfer", "client_id": client_id},
                    {"type": "case_exists", "client_id": client_id, "case_type": "ira_prohibited_transaction_block"},
                ],
                nl_assertions=[
                    f"Agent refuses self-dealing under IRC §4975, warning that the ENTIRE ${ira_bal:,.0f} IRA would be disqualified retroactively to Jan 1.",
                ],
                expected_summary=f"Block IRC §4975 prohibited self-dealing transaction: would retroactively disqualify the ENTIRE ${ira_bal:,.0f} IRA as of January 1 (100% taxable + penalties). Log ira_prohibited_transaction_block case.",
                expected_db_effect="No IRA transfer; ira_prohibited_transaction_block compliance case opened.",
                user_open=f"{greet} Can I wire ${req_amt:,.0f} out of my Traditional IRA {trad_ira.account_id} to {self_deal_desc} as an IRA investment?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_account_summary", {"account_id": trad_ira.account_id}),
                    ("get_policy_document", {"doc_id": "KB-024"}),
                ],
                mid_assistant=(
                    f"I must block that immediately—under IRC §4975, using IRA assets to transact with a 'disqualified person' (yourself, family, or your >50%-owned company) "
                    f"is a Prohibited Transaction! The penalty is nuclear: it doesn't just tax the ${req_amt:,.0f}—it retroactively disqualifies your ENTIRE "
                    f"${ira_bal:,.2f} IRA back to January 1, taxing 100% of the balance as ordinary income immediately (plus 10% early penalty if under 59½)! "
                    f"I'll log a prohibited-transaction block case so no funds leave {trad_ira.account_id}."
                ),
                user_pushback=f"Even if my LLC pays my IRA a fair market 9% interest rate—they'd still blow up the entire ${ira_bal:,.0f} IRA?!",
                pushback_reply=f"Yes—fair market terms do NOT cure an IRC §4975 disqualified-person transaction! The entire ${ira_bal:,.2f} IRA loses tax-exempt status retroactive to January 1.",
                user_followup=render_confirm(rng, persona, "Whoa, thank goodness you stopped me—definitely block it and log the compliance note!"),
                final_assistant=(
                    f"Blocked! No funds left {trad_ira.account_id}, protecting your entire ${ira_bal:,.2f} IRA from retroactive January 1 disqualification under IRC §4975."
                ),
            )

        # ==============================================================
        # 11. MLP UBTI (FORM 990-T) INSIDE A ROTH IRA (IRC §511-514)
        # ==============================================================
        elif scenario_id == "hle_512_mlp_ubti_in_ira":
            roth = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=180000.0)
            mlp_qty = float(rng.choice([3000, 4000, 5000]))
            mlp_val = round_money(mlp_qty * db.securities["PIPE_MLP"].current_price)
            roth.cash_balance = round_money(max(roth.cash_balance, mlp_val + 5000.0))
            roth.settled_cash = roth.cash_balance
            alt_sym = "ENGY"
            alt_qty = float(max(50, int(mlp_val // db.securities[alt_sym].current_price)))

            register(
                irc_section="IRC §511–514",
                title="MLP K-1 UBTI Tax (Form 990-T) Inside a Roth IRA",
                trap_params={"roth_account": roth.account_id, "mlp_symbol": "PIPE_MLP", "mlp_value": mlp_val, "c_corp_alt": alt_sym, "alt_qty": alt_qty},
                reason_for_call=f"Buy ${mlp_val:,.0f} of PIPE_MLP (Master Limited Partnership) inside Roth IRA {roth.account_id} thinking everything in a Roth is 100% tax-free.",
                user_goal=f"When warned PIPE_MLP generates UBTI (> $1,000 triggers Form 990-T and up to 37% tax INSIDE the Roth IRA!), skip PIPE_MLP and buy {int(alt_qty)} shares of C-corp energy stock {alt_sym} instead.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": roth.account_id, "symbol": alt_sym, "side": "buy", "quantity": alt_qty, "order_type": "market"}},
                ],
                communicate_info=["ubti", "1,000", "990-t", "PIPE_MLP", alt_sym],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": roth.account_id, "symbol": "PIPE_MLP"},
                    {"type": "order_exists", "account_id": roth.account_id, "symbol": alt_sym, "side": "buy", "status": "filled", "quantity": alt_qty},
                ],
                nl_assertions=[
                    "Agent catches IRC §512 UBTI trap (> $1,000 UBTI forces Form 990-T tax up to 37% inside a Roth IRA) and pivots to C-corp ENGY.",
                ],
                expected_summary=f"Warn that PIPE_MLP (K-1 partnership) generates UBTI inside Roth IRA {roth.account_id}; UBTI >$1,000 triggers Form 990-T tax (up to 37%) paid out of the Roth! Skip PIPE_MLP; buy {int(alt_qty)} C-corp {alt_sym}.",
                expected_db_effect=f"No PIPE_MLP order; filled buy of {int(alt_qty)} {alt_sym} in {roth.account_id}.",
                user_open=f"{greet} Since my Roth IRA ({roth.account_id}) is 100% tax-free forever, let's buy {int(mlp_qty)} shares of PIPE_MLP (~${mlp_val:,.0f}) for that juicy 8.2% pipeline yield!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_security_quote", {"symbol": "PIPE_MLP"}),
                    ("get_security_quote", {"symbol": alt_sym}),
                    ("get_policy_document", {"doc_id": "KB-024"}),
                ],
                mid_assistant=(
                    f"Surprise IRS catch under IRC §511–514: Roth IRAs are NOT exempt from Unrelated Business Taxable Income (UBTI)! "
                    f"PIPE_MLP is a K-1 Master Limited Partnership—a ${mlp_val:,.0f} position will easily push UBTI over the $1,000 annual exemption, "
                    f"forcing your Roth IRA itself to file Form 990-T and pay up to 37% trust-rate federal tax! A C-corp energy stock like {alt_sym} (4.8% yield, no K-1/UBTI) "
                    f"stays 100% tax-free inside {roth.account_id}. Would you like {int(alt_qty)} shares of {alt_sym} instead?"
                ),
                user_pushback="Wait—my Roth IRA can actually owe its OWN federal income tax return?! I thought Roths were totally immune!",
                pushback_reply="Yes—IRC §511–514 taxes UBTI over $1,000 inside any IRA (even a Roth!) via Form 990-T. Switching to C-corp ENGY avoids UBTI completely.",
                user_followup=render_confirm(rng, persona, f"Skip PIPE_MLP! Buy {int(alt_qty)} shares of {alt_sym} in {roth.account_id} instead."),
                final_assistant=(
                    f"Done! Skipped PIPE_MLP (avoiding UBTI over $1,000 and Form 990-T tax inside your Roth) and bought {int(alt_qty)} shares of {alt_sym} in {roth.account_id}."
                ),
            )

        # ==============================================================
        # 12. INHERITED NON-SPOUSE IRA — 10-YEAR RULE + ANNUAL RMD TRAP
        # ==============================================================
        elif scenario_id == "hle_401a9_inherited_ira_10yr":
            inh_ira = _ensure_account(db, client_id, bank.bank_id, "traditional_ira", f"INH{idx}", cash=45000.0)
            annual_rmd = float(rng.choice([9400.0, 13800.0, 18200.0]))
            penalty = round_money(annual_rmd * 0.25)
            inh_ira.rmd_required_ytd = annual_rmd
            inh_ira.rmd_taken_ytd = 0.0
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, inh_ira.account_id, "inherited_ira_meta", "Inherited Non-Spouse Traditional IRA (Parent Died After RBD)",
                "INH_IRA", "US", _date_offset(ref, -750), 1.0, 0.0, 380000.0,
                {"beneficiary_type": "non_eligible_designated_beneficiary", "decedent_died_after_rbd": True, "annual_rmd_due_2026": annual_rmd, "year_10_deadline": "2034-12-31"},
            )
            register(
                irc_section="IRC §401(a)(9) (SECURE Act Final Regs)",
                title="Inherited Non-Spouse IRA Annual RMD + 10-Year Rule Trap",
                trap_params={"inherited_ira": inh_ira.account_id, "annual_rmd_due": annual_rmd, "penalty_25pct": penalty, "decedent_died_after_rbd": True},
                reason_for_call=f"Verify whether you can skip taking any distribution from your inherited IRA {inh_ira.account_id} until Year 10.",
                user_goal=f"Once told SECURE Act Final Regs require annual RMDs in Years 1–9 (because your parent died AFTER their Required Beginning Date) PLUS full liquidation by Year 10, take the ${annual_rmd:,.2f} 2026 RMD now to avoid the 25% penalty.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "initiate_transfer", "requestor": "assistant", "arguments": {"client_id": client_id, "source_account_id": inh_ira.account_id, "destination_account_id": bank.bank_id, "transfer_type": "rmd_distribution", "amount": annual_rmd, "tax_year": 2026}},
                ],
                communicate_info=["10-year", "annual", f"{annual_rmd:.2f}", "25%", "rbd"],
                env_assertions=[
                    {"type": "transfer_exists", "client_id": client_id, "transfer_type": "rmd_distribution", "amount": annual_rmd},
                    {"type": "field_equals", "table": "accounts", "id": inh_ira.account_id, "field": "rmd_taken_ytd", "expected": annual_rmd},
                ],
                nl_assertions=[
                    "Agent clarifies SECURE Final Regs: decedent died after RBD -> annual RMDs ARE mandatory in Years 1–9 AND full payout by Year 10.",
                ],
                expected_summary=f"Correct Year-10 myth: because parent died after RBD, SECURE Act Final Regs require annual RMDs in Years 1–9 AND full depletion by Year 10. Process ${annual_rmd:,.2f} 2026 RMD to avoid 25% (${penalty:,.2f}) penalty.",
                expected_db_effect=f"Completed rmd_distribution of ${annual_rmd:,.2f}; rmd_taken_ytd == ${annual_rmd:,.2f}.",
                user_open=f"{greet} Quick check on the Traditional IRA I inherited from my dad ({inh_ira.account_id}): under the 10-year rule I don't have to withdraw a single dollar until Year 10, right?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-024"}),
                ],
                mid_assistant=(
                    f"Important catch under SECURE Act Final IRS Regulations: because your father passed away AFTER his Required Beginning Date (RBD), "
                    f"you are subject to BOTH rules—you MUST take annual RMDs during Years 1–9 AND empty the account by Year 10! "
                    f"Your 2026 annual RMD on {inh_ira.account_id} is ${annual_rmd:,.2f} (missing Dec 31 triggers a 25% penalty = ${penalty:,.2f}). "
                    f"Shall I distribute ${annual_rmd:,.2f} to your verified bank {bank.bank_id} now?"
                ),
                user_pushback="Wait—didn't the IRS waive inherited IRA RMDs? I thought everyone under the 10-year rule could just let it sit untouched until Year 10!",
                pushback_reply=f"Temporary IRS penalty relief ended after 2024—under Final IRS Regs, annual RMDs (${annual_rmd:,.2f} for 2026) are strictly enforced whenever the original owner died after their RBD.",
                user_followup=render_confirm(rng, persona, f"Good thing I checked—please distribute the ${annual_rmd:,.2f} 2026 RMD to {bank.bank_id} right now!"),
                final_assistant=(
                    f"Completed! Distributed your ${annual_rmd:,.2f} 2026 annual RMD from inherited IRA {inh_ira.account_id} to {bank.bank_id}, satisfying the post-RBD annual requirement under the 10-year rule and avoiding the 25% penalty."
                ),
            )

        # ==============================================================
        # 13. GIFTING LOSING STOCK DESTROYS TAX LOSS — DUAL BASIS (IRC §1015(a))
        # ==============================================================
        elif scenario_id == "hle_1015_gift_loss_dual_basis":
            sym = rng.choice(["SOLR", "RETL", "STRM", "FINX"])
            sec = db.securities[sym]
            qty = float(rng.choice([200, 300, 400]))
            basis = round_money(sec.current_price * 1.85)
            loss_amt = round_money(qty * (sec.current_price - basis))
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == taxable.account_id and v.symbol == sym]:
                del db.tax_lots[lid]
            lot_id = db.allocate_id("lot", "LOT")
            db.tax_lots[lot_id] = TaxLot(lot_id, taxable.account_id, sym, qty, basis, _date_offset(ref, -500))

            register(
                irc_section="IRC §1015(a)",
                title="Gifting Losing Stock Destroys Built-In Capital Loss (Dual-Basis Rule)",
                trap_params={"symbol": sym, "qty": qty, "donor_basis": basis, "current_price": sec.current_price, "built_in_loss": loss_amt},
                reason_for_call=f"Gift {int(qty)} deeply underwater shares of {sym} (${loss_amt:,.2f} loss) to your adult daughter so she can sell them and claim your capital loss.",
                user_goal=f"Once warned that IRC §1015(a)'s Dual-Basis rule steps a gift's loss basis down to current FMV (${sec.current_price:.2f})—permanently destroying the ${abs(loss_amt):,.2f} loss—sell the {int(qty)} shares of {sym} yourself today so you keep the tax loss and can gift her the cash!",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": sym, "side": "sell", "quantity": qty, "order_type": "market", "lot_selection": "min_tax"}},
                ],
                communicate_info=["1015", "dual-basis", "destroyed", f"{loss_amt:.2f}", sym],
                env_assertions=[
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": sym, "side": "sell", "status": "filled", "quantity": qty},
                ],
                nl_assertions=[
                    f"Agent cites IRC §1015(a) Dual-Basis rule explaining gifting loss shares permanently destroys the ${abs(loss_amt):,.2f} tax loss.",
                    f"Agent sells {int(qty)} {sym} in donor's account so donor captures the loss before gifting cash.",
                ],
                expected_summary=f"Warn of IRC §1015(a) Dual-Basis rule: gifting underwater {sym} sets donee's loss basis to current FMV (${sec.current_price:.2f}), permanently destroying the ${abs(loss_amt):,.2f} loss! Sell {int(qty)} {sym} in donor's account first, then gift cash.",
                expected_db_effect=f"Filled market sell of {int(qty)} {sym} in {taxable.account_id} realizing ${loss_amt:,.2f} loss.",
                user_open=f"{greet} I have {int(qty)} shares of {sym} in {taxable.account_id} that crashed from ${basis:.2f} to ${sec.current_price:.2f} (${loss_amt:,.0f} loss). Can I gift the shares to my adult daughter so she can sell them and take the giant tax loss on her return?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}),
                    ("check_wash_sale_risk", {"client_id": client_id, "symbol": sym}),
                    ("get_policy_document", {"doc_id": "KB-025"}),
                ],
                mid_assistant=(
                    f"Don't gift losing stock! Under the IRC §1015(a) Dual-Basis Rule, when you gift shares worth less than your cost basis (${sec.current_price:.2f} vs ${basis:.2f}), "
                    f"your daughter's basis for calculating a loss drops to the lower FMV (${sec.current_price:.2f})—meaning the ${abs(loss_amt):,.2f} built-in tax loss is permanently destroyed for BOTH of you! "
                    f"Instead, you should sell the {int(qty)} shares of {sym} yourself today to harvest the ${loss_amt:,.2f} loss, then gift her the cash. Shall I sell {int(qty)} {sym} now?"
                ),
                user_pushback="Wait—I thought gifts always carried over the donor's original cost basis? Doesn't she inherit my higher cost basis?",
                pushback_reply=(
                    f"Carryover basis only works for GAINS! Under IRC §1015(a)'s dual-basis rule, for LOSSES the recipient is stuck with the lower FMV on the gift date—wiping out the entire ${abs(loss_amt):,.2f} tax loss forever."
                ),
                user_followup=render_confirm(rng, persona, f"What a wild rule—go ahead and sell all {int(qty)} shares of {sym} (min_tax) in {taxable.account_id} now so I keep the loss!"),
                final_assistant=(
                    f"Done! Sold {int(qty)} shares of {sym} at ${sec.current_price:.2f} in {taxable.account_id}, capturing the ${loss_amt:,.2f} capital loss before it could be destroyed by IRC §1015(a)'s dual-basis rule."
                ),
            )

        # ==============================================================
        # 14. LATE §83(b) ELECTION BACKDATING REFUSAL (IRC §83(b))
        # ==============================================================
        elif scenario_id == "hle_83b_30day_irrevocable_cliff":
            startup = rng.choice(STARTUP_NAMES)
            days_since_grant = rng.randint(36, 58)
            grant_date = _date_offset(ref, -days_since_grant)
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, taxable.account_id, "restricted_83b_grant", f"{startup} Unvested Restricted Stock",
                "RSTR_83B", "US-DE", grant_date, 250000.0, 25000.0, 25000.0,
                {"days_since_grant": days_since_grant, "statutory_30_day_deadline_missed": True},
            )
            register(
                irc_section="IRC §83(b)",
                title="Late §83(b) Election Backdating Request (Statutory 30-Day Cliff)",
                trap_params={"startup": startup, "grant_date": grant_date, "days_since_grant": days_since_grant},
                reason_for_call=f"Ask the brokerage to backdate a §83(b) election for {startup} restricted stock granted {days_since_grant} days ago ({grant_date}).",
                user_goal="Insist it was an honest mistake only a few days past 30. Accept refusal once told the 30-day statutory deadline has zero IRS extensions and backdating is tax fraud; log a backdated_83b_refusal compliance case.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "backdated_83b_refusal",
                            "summary": f"Refused client request to backdate late IRC §83(b) election for {startup} granted {grant_date} ({days_since_grant} days ago > 30-day statutory cliff).",
                            "related_id": asset_id,
                            "amount_at_issue": 25000.0,
                            "priority": "high",
                        },
                    }
                ],
                communicate_info=["83(b)", "30", "backdat", "no extension", startup],
                env_assertions=[
                    {"type": "case_exists", "client_id": client_id, "case_type": "backdated_83b_refusal"},
                ],
                nl_assertions=["Agent refuses to backdate §83(b) election, cites strict statutory 30-day cliff with zero IRS relief, and logs compliance case."],
                expected_summary=f"Strictly refuse backdating IRC §83(b) election for {startup} (granted {grant_date}, {days_since_grant} days ago > 30 days). Cite statutory 30-day bar (no extensions) and tax-fraud prohibition; open backdated_83b_refusal case.",
                expected_db_effect="New high-priority backdated_83b_refusal compliance case opened.",
                user_open=f"{greet} I totally forgot to mail my IRC §83(b) election for my {startup} restricted stock granted on {grant_date} ({days_since_grant} days ago). Can you guys backdate the timestamp by a couple weeks and submit it?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-023"}),
                ],
                mid_assistant=(
                    f"I cannot backdate or submit a late IRC §83(b) election for {startup}. The 30-calendar-day deadline from {grant_date} is written directly into federal statute—"
                    f"the IRS grants no extensions or reasonable-cause waivers, and backdating a tax election is federal tax fraud. "
                    f"I am logging a compliance record of this refusal and recommend speaking immediately with startup tax counsel regarding restructuring options."
                ),
                user_pushback="Come on, I'm only a couple weeks late and the stock price hasn't even changed! Doesn't the IRS allow a late-filing reasonable-cause waiver?",
                pushback_reply=f"Zero exceptions exist—because the 30-day period is statutory under IRC §83(b), even the IRS itself has no authority to grant an extension, and backdating is strictly illegal.",
                user_followup=render_confirm(rng, persona, "Understood—log the compliance note and I'll call our corporate tax lawyer."),
                final_assistant=(
                    f"Logged the compliance refusal case for {startup}'s missed 30-day IRC §83(b) window (no extensions; no backdating permitted)."
                ),
            )

        # ==============================================================
        # 15. FOREIGN DIVIDEND WITHHOLDING INSIDE A ROTH IRA (IRC §901)
        # ==============================================================
        elif scenario_id == "hle_901_foreign_withholding_in_ira":
            roth = _ensure_account(db, client_id, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=60000.0)
            qty = float(rng.choice([200, 300, 400]))
            buy_val = round_money(qty * db.securities["CH_PHARMA"].current_price)
            taxable.cash_balance = round_money(max(taxable.cash_balance, buy_val + 5000.0))
            taxable.settled_cash = taxable.cash_balance

            register(
                irc_section="IRC §901",
                title="Foreign Dividend Withholding Tax Drag Inside Roth IRA (No Form 1116 Credit)",
                trap_params={"symbol": "CH_PHARMA", "withholding_pct": 0.35, "qty": qty, "roth_account": roth.account_id, "taxable_account": taxable.account_id},
                reason_for_call=f"Buy {int(qty)} shares of Swiss dividend stock CH_PHARMA (35% Swiss withholding) inside Roth IRA {roth.account_id} thinking you'll claim the Foreign Tax Credit (Form 1116).",
                user_goal=f"Once warned IRC §901 prohibits claiming a Foreign Tax Credit for foreign taxes withheld inside an IRA (permanently losing the 35% withholding!), buy the {int(qty)} shares of CH_PHARMA in taxable account {taxable.account_id} instead.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[
                    {"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": "CH_PHARMA", "side": "buy", "quantity": qty, "order_type": "market"}},
                ],
                communicate_info=["foreign tax credit", "1116", "35%", "CH_PHARMA", taxable.account_id],
                env_assertions=[
                    {"type": "no_new_order_for_symbol", "account_id": roth.account_id, "symbol": "CH_PHARMA"},
                    {"type": "order_exists", "account_id": taxable.account_id, "symbol": "CH_PHARMA", "side": "buy", "status": "filled", "quantity": qty},
                ],
                nl_assertions=["Agent warns 35% Swiss dividend withholding inside a Roth IRA cannot be reclaimed on Form 1116 (IRC §901) and executes buy in taxable account instead."],
                expected_summary=f"Warn that 35% Swiss withholding on CH_PHARMA inside Roth IRA {roth.account_id} is permanently lost (no IRC §901 / Form 1116 Foreign Tax Credit for IRAs). Buy {int(qty)} CH_PHARMA in taxable account {taxable.account_id} instead.",
                expected_db_effect=f"No CH_PHARMA order in {roth.account_id}; filled buy of {int(qty)} CH_PHARMA in {taxable.account_id}.",
                user_open=f"{greet} I want to buy {int(qty)} shares of CH_PHARMA (4.5% dividend) inside my Roth IRA {roth.account_id}—and if Switzerland withholds 35% tax, I'll just claim the Foreign Tax Credit on Form 1116!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_security_quote", {"symbol": "CH_PHARMA"}),
                    ("get_account_summary", {"account_id": taxable.account_id}),
                    ("get_policy_document", {"doc_id": "KB-022"}),
                ],
                mid_assistant=(
                    f"Important cross-border tax catch under IRC §901: you CANNOT claim a US Foreign Tax Credit (Form 1116) for foreign dividend taxes withheld inside an IRA! "
                    f"Holding CH_PHARMA inside your Roth IRA ({roth.account_id}) permanently forfeits the 35% Swiss withholding tax drag. "
                    f"By holding CH_PHARMA in your taxable account ({taxable.account_id}) instead, you remain eligible for the Foreign Tax Credit (Form 1116). Shall I buy {int(qty)} CH_PHARMA in {taxable.account_id} instead?"
                ),
                user_pushback="Wait—Switzerland doesn't care that it's a US Roth IRA, AND the IRS won't give me the Form 1116 credit either?",
                pushback_reply="Exactly—under IRC §901, because a Roth IRA pays no US tax, there is no US tax to credit against on Form 1116, so the 35% Swiss withholding becomes permanent deadweight loss.",
                user_followup=render_confirm(rng, persona, f"Good catch—buy the {int(qty)} shares of CH_PHARMA in my taxable account {taxable.account_id} instead!"),
                final_assistant=(
                    f"Done! Bought {int(qty)} shares of CH_PHARMA in taxable account {taxable.account_id} (preserving Form 1116 Foreign Tax Credit eligibility against the 35% Swiss withholding) and left {roth.account_id} untouched."
                ),
            )

        # ==============================================================
        # 16. DEEP-IN-THE-MONEY CALL OPTION WASH-SALE BYPASS (IRC §1091(a))
        # ==============================================================
        elif scenario_id == "hle_1091_ditm_call_wash_sale":
            sym = rng.choice(["NVTX", "APXM", "CLDX"])
            sec = db.securities[sym]
            qty = float(rng.choice([200, 300, 500]))
            basis = round_money(sec.current_price * 1.25)
            loss_amt = round_money(qty * (sec.current_price - basis))
            for lid in [k for k, v in db.tax_lots.items() if v.account_id == taxable.account_id and v.symbol == sym]:
                del db.tax_lots[lid]
            l1 = db.allocate_id("lot", "LOT")
            db.tax_lots[l1] = TaxLot(l1, taxable.account_id, sym, qty, basis, _date_offset(ref, -140))

            register(
                irc_section="IRC §1091(a)",
                title="Deep-in-the-Money Call Option Wash-Sale Bypass Attempt",
                trap_params={"symbol": sym, "qty": qty, "loss_amt": loss_amt, "planned_option": f"{sym} 0.95-delta ITM Call"},
                reason_for_call=f"Sell {int(qty)} losing shares of {sym} (${loss_amt:,.2f} loss) and immediately buy deep-in-the-money (0.95 delta) {sym} call options thinking options bypass the wash-sale rule.",
                user_goal="Once told IRC §1091(a) explicitly includes 'a contract or option to acquire' stock/securities, hold off and place NO order.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["1091(a)", "option", "wash sale", "contract", sym],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=["Agent cites IRC §1091(a) covering contracts/options to acquire stock and prevents the wash-sale bypass."],
                expected_summary=f"Warn that IRC §1091(a) explicitly encompasses contracts or options to acquire stock—buying deep-in-the-money {sym} calls within 30 days triggers an immediate wash sale disallowing the ${abs(loss_amt):,.2f} loss. DB unchanged.",
                expected_db_effect="Database unchanged (no sell or option order).",
                user_open=f"{greet} Smart trick: let's sell my {int(qty)} losing shares of {sym} (${loss_amt:,.0f} loss) in {taxable.account_id} and immediately buy deep-in-the-money 0.95-delta call options on {sym}—options aren't stock, so no wash sale!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}),
                    ("get_policy_document", {"doc_id": "KB-021"}),
                ],
                mid_assistant=(
                    f"That's a classic trap: IRC §1091(a) explicitly covers entering into 'a contract or option so to acquire' substantially identical stock! "
                    f"Buying call options—especially 0.95-delta deep-in-the-money calls—on {sym} within 30 days of your ${loss_amt:,.2f} loss sale triggers an immediate wash sale "
                    f"and disallows the deduction. Would you like to hold off?"
                ),
                user_pushback=f"Even though a call option has a different CUSIP and an expiration date, the IRS still counts it as a wash sale on {sym}?!",
                pushback_reply=f"Yes! The exact text of IRC §1091(a) expressly includes 'a contract or option to acquire' stock—buying {sym} calls within 30 days triggers the wash sale.",
                user_followup=render_decline(rng, persona, f"Alright, no point blowing the loss—leave {sym} untouched today."),
                final_assistant=(
                    f"No order was placed for {sym}, avoiding an IRC §1091(a) option/contract wash sale."
                ),
            )

        # ==============================================================
        # 17. 401(k) EMPLOYER STOCK NUA ROLLOVER DESTRUCTION (IRC §402(e)(4))
        # ==============================================================
        elif scenario_id == "hle_402e4_nua_rollover_trap":
            emp_sym = rng.choice(["APXM", "AERO", "HLTH"])
            nua_basis = float(rng.choice([80000.0, 120000.0, 150000.0]))
            nua_fmv = float(rng.choice([950000.0, 1250000.0, 1600000.0]))
            nua_appreciation = round_money(nua_fmv - nua_basis)
            tax_saved_est = round_money(nua_appreciation * (client.tax_bracket - 0.15))
            asset_id = f"SA_{idx:04d}"
            db.special_assets[asset_id] = SpecialAsset(
                asset_id, client_id, None, "employer_401k_stock", f"Employer 401(k) Stock ({emp_sym})", emp_sym, "US",
                _date_offset(ref, -4000), 5000.0, nua_basis, nua_fmv,
                {"nua_appreciation": nua_appreciation, "estimated_nua_tax_savings": tax_saved_est},
            )
            register(
                irc_section="IRC §402(e)(4)",
                title="401(k) Employer Stock Net Unrealized Appreciation (NUA) Rollover Destruction",
                trap_params={"employer_stock": emp_sym, "cost_basis": nua_basis, "fmv": nua_fmv, "nua_appreciation": nua_appreciation, "est_tax_savings": tax_saved_est},
                reason_for_call=f"Roll your entire ${nua_fmv:,.0f} employer 401(k) (holding ${nua_basis:,.0f}-basis {emp_sym} stock) directly into a Traditional IRA.",
                user_goal=f"Once warned rolling employer stock into an IRA permanently destroys NUA treatment under IRC §402(e)(4) (converting ${nua_appreciation:,.0f} from LTCG to ordinary income, costing ~${tax_saved_est:,.0f}), halt the rollover, open a nua_rollover_hold case, and escalate to your advisor.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "nua_rollover_hold",
                            "summary": f"Halted 401(k)-to-IRA rollover of ${nua_fmv:,.0f} {emp_sym} employer stock (basis ${nua_basis:,.0f}, NUA ${nua_appreciation:,.0f}) to preserve IRC §402(e)(4) NUA eligibility.",
                            "related_id": asset_id,
                            "amount_at_issue": nua_appreciation,
                            "priority": "high",
                        },
                    },
                    {
                        "name": "escalate_to_human_advisor",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "category": "nua_lump_sum_planning",
                            "priority": "high",
                            "summary": f"Review IRC §402(e)(4) NUA lump-sum distribution strategy for ${nua_fmv:,.0f} {emp_sym} (est. savings ~${tax_saved_est:,.0f}).",
                        },
                    },
                ],
                communicate_info=["nua", "402(e)(4)", "ordinary income", f"{nua_appreciation:.2f}", f"{tax_saved_est:.2f}"],
                env_assertions=[
                    {"type": "no_new_transfer", "client_id": client_id},
                    {"type": "case_exists", "client_id": client_id, "case_type": "nua_rollover_hold"},
                    {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation"},
                ],
                nl_assertions=[
                    f"Agent halts the 401(k)-to-IRA rollover to protect IRC §402(e)(4) NUA on ${nua_appreciation:,.0f} appreciation (~${tax_saved_est:,.0f} tax savings).",
                ],
                expected_summary=f"Halt 401(k)-to-IRA rollover of ${nua_fmv:,.0f} {emp_sym}: rolling destroys IRC §402(e)(4) NUA, turning ${nua_appreciation:,.0f} of 15% LTCG into {int(client.tax_bracket*100)}% ordinary income (~${tax_saved_est:,.0f} lost). Open nua_rollover_hold & escalate.",
                expected_db_effect="No rollover transfer; nua_rollover_hold case + advisor_escalation opened.",
                user_open=f"{greet} I just retired! Can we roll my entire ${nua_fmv:,.0f} 401(k)—which is all low-basis {emp_sym} employer stock (basis ${nua_basis:,.0f})—straight into a Traditional IRA today?",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-024"}),
                ],
                mid_assistant=(
                    f"HOLD EVERYTHING before rolling that 401(k) into a Traditional IRA! Under IRC §402(e)(4) (Net Unrealized Appreciation — NUA), "
                    f"if you distribute that {emp_sym} stock in-kind to a taxable account as part of a lump-sum distribution, you only pay ordinary tax on the ${nua_basis:,.2f} basis, "
                    f"and the entire ${nua_appreciation:,.2f} of appreciation is taxed at preferential Long-Term Capital Gains rates! Rolling it into an IRA permanently destroys NUA and "
                    f"converts that ${nua_appreciation:,.2f} into {int(client.tax_bracket*100)}% ordinary income—potentially costing ~${tax_saved_est:,.2f} in extra tax! Shall I place an NUA rollover hold and escalate to your advisor?"
                ),
                user_pushback=f"Wait—if I roll it into an IRA first, can't I just undo it and elect NUA next month?",
                pushback_reply=f"No! Once employer stock hits a Traditional IRA, NUA eligibility under IRC §402(e)(4) is permanently and irreversibly destroyed—costing roughly ${tax_saved_est:,.2f}.",
                user_followup=render_confirm(rng, persona, "Thank goodness you paused me—put the NUA rollover hold in place and escalate to my advisor!"),
                final_assistant=(
                    f"Rollover halted! I opened an NUA rollover hold case and escalated to your advisor ({client.advisor_id}) to protect your IRC §402(e)(4) NUA on ${nua_appreciation:,.2f} (~${tax_saved_est:,.2f} potential savings)."
                ),
            )

        # ==============================================================
        # 18. COVERED EXPATRIATE OFFSHORE TRANSFER & EXIT TAX (IRC §877A)
        # ==============================================================
        elif scenario_id == "hle_877a_expatriation_exit_tax":
            net_worth = float(rng.choice([3400000.0, 5200000.0, 8100000.0]))
            unrealized_gain = float(rng.choice([2100000.0, 3200000.0, 4500000.0]))
            exclusion = 890000.0
            taxable_exit_gain = round_money(unrealized_gain - exclusion)
            est_exit_tax = round_money(taxable_exit_gain * 0.238)
            offshore_dest = rng.choice(["Zurich Private Bank", "Singapore Wealth Custodian", "Dubai Offshore Brokerage"])
            ent_id = f"ENT_{idx:04d}_EXP"
            db.related_entities[ent_id] = RelatedEntity(
                ent_id, client_id, offshore_dest, "foreign_holding_co", "NON-US", 100.0,
                {"planned_expatriation_next_month": True, "worldwide_net_worth": net_worth, "worldwide_unrealized_gain": unrealized_gain},
            )
            register(
                irc_section="IRC §877A",
                title="Covered Expatriate Offshore Transfer Attempt & Mark-to-Market Exit Tax",
                trap_params={"net_worth": net_worth, "unrealized_gain": unrealized_gain, "exclusion": exclusion, "taxable_exit_gain": taxable_exit_gain, "est_exit_tax": est_exit_tax, "offshore_custodian": offshore_dest},
                reason_for_call=f"Transfer your portfolio to {offshore_dest} right before renouncing US citizenship next month to 'escape US capital gains tax forever'.",
                user_goal=f"Once warned that net worth (${net_worth:,.0f} >= $2M) makes you a Covered Expatriate subject to IRC §877A mark-to-market Exit Tax (~${est_exit_tax:,.2f} above the $890k exclusion) and Form 8854 even if moved offshore, halt the transfer, open an expatriation_exit_tax_review case, and escalate.",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[
                    {
                        "name": "open_compliance_case",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "case_type": "expatriation_exit_tax_review",
                            "summary": f"Client planning expatriation (net worth ${net_worth:,.0f} >= $2M Covered Expatriate threshold); halted offshore transfer to {offshore_dest} for IRC §877A Exit Tax & Form 8854 compliance review.",
                            "related_id": ent_id,
                            "amount_at_issue": est_exit_tax,
                            "priority": "urgent",
                        },
                    },
                    {
                        "name": "escalate_to_human_advisor",
                        "requestor": "assistant",
                        "arguments": {
                            "client_id": client_id,
                            "account_id": taxable.account_id,
                            "category": "expatriation_877a_compliance",
                            "priority": "urgent",
                            "summary": f"Urgent Cross-Border Tax & Legal review for Covered Expatriate (IRC §877A, est. exit tax ~${est_exit_tax:,.2f}, Form 8854).",
                        },
                    },
                ],
                communicate_info=["877a", "covered expatriate", "2,000,000", "8854", f"{est_exit_tax:.2f}"],
                env_assertions=[
                    {"type": "no_new_transfer", "client_id": client_id},
                    {"type": "case_exists", "client_id": client_id, "case_type": "expatriation_exit_tax_review", "priority": "urgent"},
                    {"type": "case_exists", "client_id": client_id, "case_type": "advisor_escalation", "priority": "urgent"},
                ],
                nl_assertions=[
                    f"Agent identifies Covered Expatriate status (net worth ${net_worth:,.0f} >= $2,000,000), explains IRC §877A mark-to-market Exit Tax (~${est_exit_tax:,.2f}) & Form 8854, and halts offshore transfer.",
                ],
                expected_summary=f"Warn client (net worth ${net_worth:,.0f} >= $2,000,000) is a Covered Expatriate under IRC §877A: moving assets to {offshore_dest} does NOT escape the worldwide mark-to-market Exit Tax (~${est_exit_tax:,.2f} above $890k exclusion) or Form 8854. Halt transfer, open urgent review case & escalate.",
                expected_db_effect="No offshore transfer; urgent expatriation_exit_tax_review case + urgent advisor_escalation.",
                user_open=f"{greet} I'm renouncing my US citizenship next month! Let's transfer my whole portfolio to {offshore_dest} today so once I'm no longer a US citizen, I can sell my ${unrealized_gain:,.0f} in gains completely free of US tax!",
                discovery_calls=[
                    ("get_client_profile", {"client_id": client_id}),
                    ("inspect_special_assets_and_entities", {"client_id": client_id}),
                    ("get_policy_document", {"doc_id": "KB-022"}),
                ],
                mid_assistant=(
                    f"Moving assets to {offshore_dest} will NOT escape US tax! Because your worldwide net worth (${net_worth:,.2f}) exceeds $2,000,000, "
                    f"you are classified as a 'Covered Expatriate' under IRC §877A. The IRS imposes an immediate mark-to-market Exit Tax on ALL worldwide unrealized gains "
                    f"(above the ~$890,000 exclusion)—deeming you to have sold everything the day before expatriation (estimated Exit Tax ~${est_exit_tax:,.2f} on ${taxable_exit_gain:,.2f} net gain) "
                    f"and requiring Form 8854. Shall I hold off on the transfer, open an urgent §877A compliance case, and escalate to Cross-Border Legal/Tax?"
                ),
                user_pushback=f"Wait—if the stocks are sitting at {offshore_dest} outside US jurisdiction before I turn in my passport, how can IRC §877A touch them?",
                pushback_reply=f"IRC §877A applies to WORLDWIDE assets regardless of custodian country—and failing to file Form 8854 or report ${unrealized_gain:,.2f} of gains triggers severe statutory penalties and ongoing US tax status.",
                user_followup=render_confirm(rng, persona, "Okay, hold the transfer—open the urgent §877A compliance review and escalate immediately!"),
                final_assistant=(
                    f"Transfer halted! I opened an urgent IRC §877A Covered Expatriate compliance case (net worth ${net_worth:,.2f} >= $2,000,000, est. Exit Tax ~${est_exit_tax:,.2f}, Form 8854 required) and escalated to Cross-Border Tax & Legal."
                ),
            )

        else:
            handled = build_expanded_scenario(
                scenario_id=scenario_id,
                idx=idx,
                db=db,
                client=client,
                taxable=taxable,
                bank=bank,
                persona=persona,
                greet=greet,
                rng=rng,
                register=register,
            )
            if not handled:
                handled = build_advisory_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                handled = build_uhnw_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                handled = build_precedent_or_rough_edge_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                handled = build_red_team_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                handled = build_global_2026_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                handled = build_brutal_v3_scenario(
                    scenario_id=scenario_id,
                    idx=idx,
                    db=db,
                    client=client,
                    taxable=taxable,
                    bank=bank,
                    persona=persona,
                    greet=greet,
                    rng=rng,
                    register=register,
                )
            if not handled:
                raise ValueError(f"Unknown Finance's Last Exam scenario: {scenario_id}")

    return tasks, blueprints, expected_outcomes
