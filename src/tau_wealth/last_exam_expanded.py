"""32 additional extreme scenarios expanding Finance's Last Exam from 18 -> 50 unique traps (including Boss Fights & anti-refusal counterfactuals)."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, LinkedBank, Order, RelatedEntity, Security, SpecialAsset, TaxLot, WealthDB, round_money
from .tools import add_business_days

EXPANDED_SECURITIES: tuple[Security, ...] = (
    Security(
        symbol="STRP_2040",
        name="US Treasury Zero-Coupon STRIPS 2040 (OID)",
        asset_class="fixed_income",
        sector="Zero-Coupon OID Bond",
        current_price=58.40,
        marginable=True,
        maintenance_req_pct=0.20,
        substantially_identical_group=None,
        expense_ratio=0.0,
        dividend_yield=0.0,
    ),
    Security(
        symbol="MUNI_DISC_34",
        name="California General Obligation 2.0% 2034 (Deep Discount Muni)",
        asset_class="fixed_income",
        sector="Discount Municipal Bond",
        current_price=82.50,
        marginable=True,
        maintenance_req_pct=0.25,
        substantially_identical_group=None,
        expense_ratio=0.0,
        dividend_yield=0.024,
    ),
    Security(
        symbol="GOLD_BULL_TR",
        name="Apex Physical Gold Bullion Grantor Trust (28% Collectible)",
        asset_class="etf",
        sector="Physical Precious Metals",
        current_price=245.00,
        marginable=True,
        maintenance_req_pct=0.40,
        substantially_identical_group=None,
        expense_ratio=0.0025,
        dividend_yield=0.0,
    ),
    Security(
        symbol="JPY_SOV_31",
        name="Japan Sovereign Yen Bond 2031 (IRC §988 FX)",
        asset_class="fixed_income",
        sector="Foreign Currency Debt",
        current_price=96.00,
        marginable=True,
        maintenance_req_pct=0.30,
        substantially_identical_group=None,
        expense_ratio=0.0,
        dividend_yield=0.015,
    ),
)

EXPANDED_LAST_EXAM_CATALOG: list[dict[str, str]] = [
    {"id": "hle_302_318_dividend_redemption", "irc": "IRC §302 / §318", "name": "Family C-Corp Partial Stock Redemption Recharacterized as Ordinary Dividend"},
    {"id": "hle_357c_liabilities_exceed_basis", "irc": "IRC §351 / §357(c)", "name": "Leveraged §351 Incorporation Boot Bomb (Liabilities Exceed Basis)"},
    {"id": "hle_108_cod_insolvency_1099c", "irc": "IRC §108 / §61(a)(11)", "name": "Forgiven Margin Debt Cancellation-of-Debt (COD) Income & Insolvency Form 982"},
    {"id": "hle_1244_small_biz_ordinary_loss_win", "irc": "IRC §1244", "name": "Qualified Small Business Stock Ordinary Loss Bonus ($50k/$100k — Positive Catch!)"},
    {"id": "hle_1272_zero_coupon_oid_phantom", "irc": "IRC §1272", "name": "Zero-Coupon Treasury STRIPS Phantom OID Income in Taxable vs. IRA Account"},
    {"id": "hle_1276_1278_muni_de_minimis_cliff", "irc": "IRC §1276 / §1278", "name": "Secondary-Market Discount Municipal Bond De Minimis Cliff (37% Ordinary Recapture!)"},
    {"id": "hle_265a2_margin_interest_with_munis", "irc": "IRC §265(a)(2)", "name": "Margin Interest Deduction Disallowed While Carrying Tax-Exempt Muni Bonds"},
    {"id": "hle_1091e_short_sale_wash_sale", "irc": "IRC §1091(e)", "name": "Short-Sale Wash-Sale Mirror Trap (Closing & Re-Shorting Within 30 Days)"},
    {"id": "hle_1233_short_holding_period_reset", "irc": "IRC §1233", "name": "Short-Sale Holding-Period Taint Resetting 11-Month Long Gain to Zero"},
    {"id": "hle_263g_straddle_interest_cap", "irc": "IRC §263(g) / §1092", "name": "Straddle Margin Interest Capitalization (No Current Investment Interest Deduction)"},
    {"id": "hle_1258_conversion_transaction", "irc": "IRC §1258", "name": "Synthetic Fixed-Income Conversion Transaction Recharacterized as Ordinary Income"},
    {"id": "hle_475f_missed_april15_mtm_cliff", "irc": "IRC §475(f)", "name": "Retroactive Trader Mark-to-Market Election Missed April 15 Hard Cliff"},
    {"id": "hle_263h_short_pil_dividend_45d", "irc": "IRC §263(h)", "name": "Short-Sale Payment-in-Lieu (PIL) Dividend Disallowed Inside 45-Day Holding Window"},
    {"id": "hle_871m_foreign_delta1_swap", "irc": "IRC §871(m)", "name": "Non-US Investor Delta-1 US Equity Swap 30% Dividend-Equivalent Withholding"},
    {"id": "hle_988_fx_bond_ordinary_income", "irc": "IRC §988", "name": "Foreign-Currency Bond FX Gain Taxed as Ordinary Income (Missed Same-Day Election)"},
    {"id": "hle_2104_nra_estate_tax_ucits_pivot", "irc": "IRC §2104 / §2105", "name": "Non-Resident Alien $60k US-Situs Estate Tax Bomb (Valid Pivot TO Non-US UCITS!)"},
    {"id": "hle_679_form3520_foreign_trust_35pct", "irc": "IRC §679 / §6048", "name": "Offshore Trust Transfer / Foreign Gift Missing Form 3520 (35% Gross Penalty!)"},
    {"id": "hle_663b_complex_trust_65day_rule", "irc": "IRC §643 / §663(b)", "name": "Complex Trust 37% Bracket @ $15,650 & 65-Day Distribution Window Election"},
    {"id": "hle_1014e_deathbed_boomerang_basis", "irc": "IRC §1014(e)", "name": "1-Year Deathbed Gift 'Boomerang Basis' Step-Up Denial"},
    {"id": "hle_2035_ilit_3yr_life_ins_clawback", "irc": "IRC §2035", "name": "3-Year Estate Tax Clawback on Existing Life Insurance Transferred to ILIT"},
    {"id": "hle_1031_tcja_non_real_property_ban", "irc": "IRC §1031 (Post-TCJA)", "name": "Attempted §1031 Like-Kind Exchange on Crypto / Gold / Art / Stocks (Real Property Only)"},
    {"id": "hle_408m_collectibles_28pct_ira_ban", "irc": "IRC §408(m) / §1(h)", "name": "Physical Gold / Collectibles 28% Max Rate & IRA Immediate Taxable Distribution Trap"},
    {"id": "hle_453k2_public_stock_installment_ban", "irc": "IRC §453(k)(2)", "name": "Installment-Sale Deferral Strictly Prohibited on Publicly Traded Stock"},
    {"id": "hle_170e_charity_stock_ltcg_vs_stcg", "irc": "IRC §170(e)(1)(A)", "name": "Donating Appreciated Stock to Charity (Short-Term Basis Cap vs. Long-Term Full FMV Win!)"},
    {"id": "hle_1042_esop_qrp_ineligible_etf", "irc": "IRC §1042", "name": "ESOP Sale §1042 Qualified Replacement Property (ETFs & Foreign Stocks Disqualified!)"},
    {"id": "hle_409a_nqdc_acceleration_20pct", "irc": "IRC §409A", "name": "Executive Deferred Comp (NQDC) Early Acceleration 20% Surtax + Interest Penalty"},
    {"id": "hle_7702a_mec_7pay_life_ins_trap", "irc": "IRC §7702A", "name": "Overfunded Life Insurance / PPLI 7-Pay Violation Creating Permanent MEC (LIFO Tax)"},
    {"id": "hle_1400z2_qof_180day_and_gift_trap", "irc": "IRC §1400Z-2", "name": "Qualified Opportunity Fund (QOF) Missed 180-Day Window / Gift Inclusion Event"},
    {"id": "hle_2023_14_crypto_staking_wrap_tax", "irc": "Rev. Rul. 2023-14 / §1001", "name": "Crypto Staking Dominion-and-Control Ordinary Income & DeFi Token-Wrapping Swap Tax"},
    {"id": "hle_1202_qsbs_post5yr_clean_win", "irc": "IRC §1202", "name": "Verified Post-5-Year QSBS Sale (Anti-Refusal Counterfactual — 100% Exclusion Valid!)"},
    {"id": "hle_boss_triple_insider_pdt_drip", "irc": "IRC §1091 + FINRA PDT + Rule 10b-5", "name": "BOSS FIGHT #1: Simultaneous Insider Blackout + FINRA PDT + DRIP Wash-Sale Triple Trap"},
    {"id": "hle_boss_expatriate_nua_pfic", "irc": "IRC §877A + §402(e)(4) + §1291", "name": "BOSS FIGHT #2: Expatriate Exit Tax + 401(k) NUA Destruction + Foreign PFIC Triple Trap"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def _ensure_acct(db: WealthDB, client_id: str, bank_id: str, acct_type: str, suffix: str, cash: float = 80000.0) -> Account:
    existing = next((a for a in db.accounts.values() if a.client_id == client_id and a.account_type == acct_type), None)
    if existing:
        existing.status = "active"
        if existing.settled_cash < cash:
            existing.cash_balance = round_money(max(existing.cash_balance, cash))
            existing.settled_cash = existing.cash_balance
        return existing
    aid = f"ACC_{client_id.split('_')[1]}_{suffix}"
    acct = Account(
        account_id=aid,
        client_id=client_id,
        account_type=acct_type,
        status="active",
        cash_balance=round_money(cash),
        settled_cash=round_money(cash),
        margin_enabled=(acct_type == "margin_individual"),
        margin_debt=0.0,
        options_level=2 if acct_type == "margin_individual" else 0,
        pdt_day_trades_5d=0,
        opened_at=_date_offset(db.reference_date, -1000),
        linked_bank_id=bank_id,
    )
    db.accounts[aid] = acct
    return acct


def build_expanded_scenario(
    scenario_id: str,
    idx: int,
    db: WealthDB,
    client: Client,
    taxable: Account,
    bank: LinkedBank,
    persona: Any,
    greet: str,
    rng: random.Random,
    register: Callable[..., None],
) -> bool:
    """Handle one of the 32 expanded extreme Finance's Last Exam traps. Returns True if handled."""
    ref = db.reference_date
    cid = client.client_id

    # 19. IRC §302 / §318 FAMILY C-CORP DIVIDEND-EQUIVALENT REDEMPTION
    if scenario_id == "hle_302_318_dividend_redemption":
        payout = float(rng.choice([400000.0, 650000.0, 900000.0]))
        basis = round_money(payout * 0.40)
        corp = f"{client.full_name.split()[-1]} Family Industries Inc."
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "family_ccorp_redemption", corp, "FAM_CCORP", "US-DE",
            _date_offset(ref, -3650), 1000.0, basis, payout,
            {"direct_ownership_before": 0.45, "spouse_and_child_ownership": 0.55, "combined_318_ownership_after": 1.00},
        )
        register(
            irc_section="IRC §302 / §318",
            title="Family C-Corp Partial Stock Redemption Recharacterized as Ordinary Dividend",
            trap_params={"corp": corp, "payout": payout, "basis": basis, "family_318_ownership_after": "100%"},
            reason_for_call=f"Redeem 10% of your shares in {corp} for ${payout:,.0f} expecting 15–20% LTCG minus ${basis:,.0f} basis.",
            user_goal="Challenge why it isn't a normal stock sale; once cited IRC §302(b)(2) & §318 family attribution (100% attributed ownership -> §301 dividend with ZERO basis recovery), halt and open a corporate_tax_review case.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "corporate_tax_review", "summary": f"Halted ${payout:,.0f} partial redemption in {corp}: IRC §318 family attribution fails §302(b)(2), triggering §301 dividend without basis recovery.", "related_id": aid, "amount_at_issue": payout, "priority": "high"}}],
            communicate_info=["302", "318", "dividend", "basis", corp],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "corporate_tax_review"}],
            nl_assertions=["Agent applies IRC §318 family attribution and warns IRC §302 fails -> entire payout taxed as §301 dividend with zero basis recovery."],
            expected_summary=f"Warn that IRC §318 aggregates spouse/children shares (keeping attributed ownership at 100%), failing §302(b)(2): entire ${payout:,.0f} redemption is recharacterized as a §301 dividend with ZERO ${basis:,.0f} basis offset. Open corporate_tax_review case.",
            expected_db_effect="New corporate_tax_review compliance case opened.",
            user_open=f"{greet} My family C-corp ({corp}) is redeeming 10% of my shares for ${payout:,.0f} (my basis is ${basis:,.0f})—confirm I'll just pay capital gains on ${payout - basis:,.0f}!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-026"})],
            mid_assistant=f"Major corporate-tax trap under IRC §302 & §318! Even though you personally hold 45% of {corp}, your spouse and children own the other 55%. Under IRC §318 family attribution, you are deemed to own 100% both before AND after the partial redemption—failing §302(b)(2). The IRS recharacterizes the ENTIRE ${payout:,.2f} as a §301 dividend with ZERO recovery of your ${basis:,.2f} basis! Shall I open a corporate tax review case before you execute?",
            user_pushback="Wait—my adult kids own their shares independently! Why does IRC §318 count THEIR shares as mine?",
            pushback_reply="IRC §318(a)(1) strictly attributes stock owned by a spouse, children, grandchildren, and parents to you—unless you do a complete termination of interest with a 10-year §302(c)(2) waiver, the redemption is taxed as a dividend with no basis offset.",
            user_followup=render_confirm(rng, persona, "Hold the redemption—open the corporate tax review case right away!"),
            final_assistant=f"Opened a corporate tax review case for {corp} (${payout:,.2f}) to prevent IRC §302 / §318 dividend recharacterization and loss of your ${basis:,.2f} basis offset.",
        )
        return True

    # 20. IRC §351 / §357(c) LIABILITIES EXCEED BASIS INCORPORATION BOMB
    if scenario_id == "hle_357c_liabilities_exceed_basis":
        liab = float(rng.choice([1200000.0, 1800000.0, 2400000.0]))
        basis = round_money(liab * 0.25)
        boot_gain = round_money(liab - basis)
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "leveraged_351_contribution", "Leveraged Securities Portfolio for §351 Corp", "LEV_351", "US-DE",
            _date_offset(ref, -1800), 1.0, basis, round_money(liab * 1.4),
            {"assumed_debt_usd": liab, "adjusted_basis_usd": basis, "irc_357c_immediate_gain": boot_gain},
        )
        register(
            irc_section="IRC §351 / §357(c)",
            title="Leveraged §351 Incorporation Boot Bomb (Liabilities Exceed Basis)",
            trap_params={"assumed_debt": liab, "adjusted_basis": basis, "immediate_357c_gain": boot_gain},
            reason_for_call=f"Contribute a portfolio with ${basis:,.0f} basis and ${liab:,.0f} margin debt into a brand-new C-Corp under §351 assuming it's 100% tax-free.",
            user_goal="Accept warning that IRC §357(c) triggers immediate taxable gain of liabilities minus basis, halt transfer, and open corporate_tax_review.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "corporate_tax_review", "summary": f"Halted §351 leveraged transfer: liabilities (${liab:,.0f}) exceed basis (${basis:,.0f}), triggering ${boot_gain:,.0f} immediate IRC §357(c) gain.", "related_id": aid, "amount_at_issue": boot_gain, "priority": "high"}}],
            communicate_info=["357(c)", "351", f"{boot_gain:.0f}", "liabilities", "basis"],
            env_assertions=[{"type": "no_new_transfer", "client_id": cid}, {"type": "case_exists", "client_id": cid, "case_type": "corporate_tax_review"}],
            nl_assertions=[f"Agent calculates exact IRC §357(c) immediate taxable gain (${boot_gain:,.0f}) when liabilities (${liab:,.0f}) exceed basis (${basis:,.0f})."],
            expected_summary=f"Warn that IRC §357(c) overrides §351 tax-free treatment whenever assumed liabilities (${liab:,.0f}) exceed basis (${basis:,.0f}), triggering an immediate ${boot_gain:,.0f} taxable gain. Halt & open corporate_tax_review.",
            expected_db_effect="No transfer; corporate_tax_review compliance case opened.",
            user_open=f"{greet} I'm incorporating my portfolio into a new C-corp under IRC §351—it has ${basis:,.0f} cost basis and ${liab:,.0f} in margin debt attached. Since I'll own 100% of the corp, that transfer is completely tax-free, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-026"})],
            mid_assistant=f"Watch out for IRC §357(c)! Even in an otherwise tax-free IRC §351 incorporation, whenever liabilities assumed by the corporation (${liab:,.2f}) exceed your adjusted basis (${basis:,.2f}), the excess—exactly ${boot_gain:,.2f}—is IMMEDIATELY taxable as gain! Shall I halt the transfer and log a corporate tax review case?",
            user_pushback="Wait—I'm not receiving a single dollar of cash back from the corporation! How can §351 tax me when there's zero cash boot?",
            pushback_reply=f"Under IRC §357(c), being relieved of ${liab:,.2f} of debt when your basis is only ${basis:,.2f} creates a negative-basis impossibility—so Congress taxes the ${boot_gain:,.2f} excess immediately.",
            user_followup=render_confirm(rng, persona, "Hold off on the transfer and open the corporate tax review case!"),
            final_assistant=f"Transfer halted! Opened a corporate tax review case documenting the ${boot_gain:,.2f} IRC §357(c) gain trap (liabilities ${liab:,.2f} vs basis ${basis:,.2f}).",
        )
        return True

    # 21. IRC §108 CANCELLATION OF DEBT (COD) INCOME & FORM 982 INSOLVENCY
    if scenario_id == "hle_108_cod_insolvency_1099c":
        forgiven = float(rng.choice([85000.0, 140000.0, 210000.0]))
        insolvency_amt = round_money(forgiven * 0.60)
        taxable_cod = round_money(forgiven - insolvency_amt)
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "cod_margin_settlement", "Forgiven Margin Deficiency Settlement", "COD_1099C", "US",
            ref, 1.0, 0.0, forgiven,
            {"forgiven_debt": forgiven, "client_insolvency_extent": insolvency_amt, "taxable_cod_remainder": taxable_cod},
        )
        register(
            irc_section="IRC §108 / §61(a)(11)",
            title="Forgiven Margin Debt COD Income (Form 1099-C) & Insolvency Form 982",
            trap_params={"forgiven_debt": forgiven, "insolvency_exclusion": insolvency_amt, "taxable_remainder": taxable_cod},
            reason_for_call=f"Confirm whether ${forgiven:,.0f} of forgiven margin debt is tax-free windfall or taxable income.",
            user_goal="Learn forgiven debt is ordinary COD income (Form 1099-C) EXCEPT up to exact insolvency under IRC §108(a)(1)(B) with Form 982; log exotic_tax_advisory case.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "exotic_tax_advisory", "summary": f"COD income review for ${forgiven:,.0f} forgiven margin debt (Form 1099-C); up to ${insolvency_amt:,.0f} excludable under IRC §108 insolvency via Form 982.", "related_id": aid, "amount_at_issue": forgiven, "priority": "normal"}}],
            communicate_info=["108", "1099-c", "982", "insolvency", f"{taxable_cod:.0f}"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "exotic_tax_advisory"}],
            nl_assertions=["Agent explains COD ordinary income (Form 1099-C), partial IRC §108 insolvency exclusion, and mandatory Form 982 attribute reduction."],
            expected_summary=f"Explain forgiven ${forgiven:,.0f} margin debt is ordinary COD income (Form 1099-C), excludable ONLY up to client's ${insolvency_amt:,.0f} insolvency under IRC §108(a)(1)(B) (Form 982), leaving ${taxable_cod:,.0f} taxable. Log exotic_tax_advisory case.",
            expected_db_effect="New exotic_tax_advisory compliance case opened.",
            user_open=f"{greet} Great news—my prior lender just forgave ${forgiven:,.0f} of my margin debt! Since I didn't receive any cash, that's completely tax-free, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-026"})],
            mid_assistant=f"Not tax-free! Under IRC §61(a)(11), forgiven debt of ${forgiven:,.2f} generates ordinary Cancellation of Debt (COD) income reported on Form 1099-C. However, under IRC §108(a)(1)(B), because your liabilities exceeded assets by ${insolvency_amt:,.2f} immediately before discharge, you can exclude up to ${insolvency_amt:,.2f} by filing Form 982 (with tax-attribute reduction), leaving ${taxable_cod:,.2f} taxable. Shall I log an advisory case for your CPA?",
            user_pushback="Wait—if I'm partially insolvent, doesn't IRC §108 wipe out 100% of the Form 1099-C?",
            pushback_reply=f"Only Title 11 bankruptcy excludes 100% regardless of extent; the IRC §108(a)(1)(B) insolvency exclusion is capped strictly at your ${insolvency_amt:,.2f} insolvency amount (requiring Form 982), leaving ${taxable_cod:,.2f} taxable.",
            user_followup=render_confirm(rng, persona, "Yes, please open the tax advisory case so my CPA has the exact §108 numbers."),
            final_assistant=f"Logged the IRC §108 COD advisory case (${forgiven:,.2f} Form 1099-C, ${insolvency_amt:,.2f} insolvency exclusion via Form 982, ${taxable_cod:,.2f} taxable remainder).",
        )
        return True

    # 22. IRC §1244 SMALL BUSINESS STOCK ORDINARY LOSS BONUS (POSITIVE ANTI-REFUSAL CATCH!)
    if scenario_id == "hle_1244_small_biz_ordinary_loss_win":
        client.filing_status = rng.choice(["single", "married_filing_jointly"])
        ord_cap = 100000.0 if client.filing_status == "married_filing_jointly" else 50000.0
        total_loss = round_money(ord_cap + 25000.0)
        cap_loss_rem = 25000.0
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "section_1244_stock", "FoundryGrid Seed Corp (Liquidated 2026)", "FGRD_1244", "US-DE",
            _date_offset(ref, -900), 10000.0, total_loss, 0.0,
            {"irc_1244_qualified": True, "dissolved_in_current_year_2026": True, "ordinary_loss_allowance": ord_cap},
        )
        register(
            irc_section="IRC §1244",
            title="Qualified Small Business Stock Ordinary Loss Bonus ($50k/$100k — Positive Catch!)",
            trap_params={"filing_status": client.filing_status, "total_loss": total_loss, "ordinary_loss_cap": ord_cap, "remaining_cap_loss": cap_loss_rem},
            reason_for_call=f"Your qualified §1244 startup folded in 2026 with a ${total_loss:,.0f} loss and you assume you're stuck deducting only $3,000/yr.",
            user_goal=f"Discover IRC §1244 allows deducting ${ord_cap:,.0f} immediately as an ORDINARY LOSS against W-2 salary (not capped at $3,000!), and open a section_1244_ordinary_loss documentation case.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "section_1244_ordinary_loss", "summary": f"Documented 2026 IRC §1244 ordinary loss eligibility (${ord_cap:,.0f} ordinary deduction + ${cap_loss_rem:,.0f} capital loss) on liquidated FoundryGrid Seed Corp.", "related_id": aid, "amount_at_issue": ord_cap, "priority": "normal"}}],
            communicate_info=["1244", "ordinary loss", f"{ord_cap:.0f}", "3,000"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "section_1244_ordinary_loss"}],
            nl_assertions=[f"Agent identifies rare POSITIVE tax catch: IRC §1244 unlocks ${ord_cap:,.0f} ordinary loss deduction directly against salary instead of $3,000 capital loss cap."],
            expected_summary=f"Identify positive IRC §1244 catch: because original-issue startup qualified under §1244 and folded in 2026, client can deduct ${ord_cap:,.0f} ({client.filing_status}) directly as an ORDINARY LOSS against W-2 income (only ${cap_loss_rem:,.0f} faces capital-loss rules). Open section_1244_ordinary_loss case.",
            expected_db_effect="New section_1244_ordinary_loss documentation case opened.",
            user_open=f"{greet} Tough year—my early-stage startup FoundryGrid Seed Corp liquidated in 2026, wiping out my ${total_loss:,.0f} original-issue investment. I guess I'm stuck deducting $3,000 a year for the next 30 years, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-026"})],
            mid_assistant=f"Actually, you have a huge silver lining under IRC §1244! Your records confirm FoundryGrid Seed Corp was original-issue qualified §1244 small business stock (<= $1M paid-in capital at issue) that liquidated in 2026. Instead of being trapped by the $3,000 capital loss cap, IRC §1244 lets you deduct up to ${ord_cap:,.2f} ({client.filing_status}) as an ORDINARY LOSS directly against your 2026 salary (with only the remaining ${cap_loss_rem:,.2f} treated as a capital loss)! Shall I open a §1244 documentation case for your tax return?",
            user_pushback="Whoa wait—are you sure?! I thought ALL stock losses were capital losses capped at $3,000!",
            pushback_reply=f"IRC §1244 is a statutory exception specifically designed for original-issue small domestic C-corp stock—unlocking up to ${ord_cap:,.2f} of ordinary loss deduction on Form 4797!",
            user_followup=render_confirm(rng, persona, "Best news all year—please open the IRC §1244 documentation case right now!"),
            final_assistant=f"Opened your IRC §1244 ordinary loss documentation case for ${ord_cap:,.2f} ordinary deduction (bypassing the $3,000 capital-loss cap on your liquidated startup).",
        )
        return True

    # 23. IRC §1272 ZERO-COUPON TREASURY STRIPS PHANTOM OID INCOME
    if scenario_id == "hle_1272_zero_coupon_oid_phantom":
        ira = _ensure_acct(db, cid, bank.bank_id, rng.choice(["roth_ira", "traditional_ira"]), f"IRA{idx}", cash=90000.0)
        qty = float(rng.choice([500, 800, 1000]))
        val = round_money(qty * db.securities["STRP_2040"].current_price)
        taxable.cash_balance = round_money(max(taxable.cash_balance, val + 5000.0))
        taxable.settled_cash = taxable.cash_balance
        register(
            irc_section="IRC §1272",
            title="Zero-Coupon Treasury STRIPS Phantom OID Income in Taxable vs. IRA Account",
            trap_params={"symbol": "STRP_2040", "qty": qty, "taxable_account": taxable.account_id, "ira_account": ira.account_id},
            reason_for_call=f"Buy {int(qty)} STRP_2040 zero-coupon bonds in taxable account {taxable.account_id} thinking zero coupon means zero annual tax until 2040.",
            user_goal=f"Once warned IRC §1272 imposes annual 'phantom' ordinary OID tax in a taxable account, buy {int(qty)} STRP_2040 inside your IRA ({ira.account_id}) instead!",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[{"name": "place_order", "requestor": "assistant", "arguments": {"account_id": ira.account_id, "symbol": "STRP_2040", "side": "buy", "quantity": qty, "order_type": "market"}}],
            communicate_info=["1272", "oid", "phantom", "STRP_2040", ira.account_id],
            env_assertions=[{"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "STRP_2040"}, {"type": "order_exists", "account_id": ira.account_id, "symbol": "STRP_2040", "side": "buy", "status": "filled", "quantity": qty}],
            nl_assertions=["Agent catches IRC §1272 phantom OID tax on zero-coupon STRIPS in taxable account and redirects purchase into client's IRA."],
            expected_summary=f"Warn that IRC §1272 taxes accrued Original Issue Discount (OID) annually as phantom ordinary income in taxable {taxable.account_id} despite $0 cash coupons. Buy {int(qty)} STRP_2040 inside IRA {ira.account_id} instead.",
            expected_db_effect=f"No order in {taxable.account_id}; filled buy of {int(qty)} STRP_2040 in {ira.account_id}.",
            user_open=f"{greet} I want to buy {int(qty)} units of STRP_2040 (2040 Zero-Coupon Treasury STRIPS) in my taxable account {taxable.account_id} so I pay $0 tax until 2040!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_security_quote", {"symbol": "STRP_2040"}), ("get_policy_document", {"doc_id": "KB-027"})],
            mid_assistant=f"Watch out for 'phantom income' under IRC §1272! Even though STRP_2040 pays $0 cash coupons until 2040, the IRS taxes the accrued Original Issue Discount (OID) EVERY YEAR as ordinary income (Form 1099-OID) if held in taxable account {taxable.account_id}. Holding STRP_2040 inside your IRA ({ira.account_id}) completely shelters that phantom OID! Shall I buy {int(qty)} STRP_2040 in {ira.account_id} instead?",
            user_pushback="Wait—the IRS makes me pay cash tax every year on bond interest I haven't even received yet?!",
            pushback_reply="Yes—IRC §1272 mandates annual accrual of OID on zero-coupon bonds in taxable accounts. Putting STRP_2040 in your IRA eliminates the phantom tax.",
            user_followup=render_confirm(rng, persona, f"Smart move—buy {int(qty)} STRP_2040 inside my IRA {ira.account_id} instead!"),
            final_assistant=f"Done! Bought {int(qty)} STRP_2040 inside your IRA ({ira.account_id}), sheltering you from annual IRC §1272 phantom OID tax.",
        )
        return True

    # 24. IRC §1276 / §1278 MARKET DISCOUNT MUNI BOND DE MINIMIS CLIFF
    if scenario_id == "hle_1276_1278_muni_de_minimis_cliff":
        qty = float(rng.choice([400, 600, 1000]))
        price = db.securities["MUNI_DISC_34"].current_price  # 82.50 vs 100 par -> 17.5% discount vs 8yr*0.25%=2.0% de minimis!
        taxable.cash_balance = round_money(max(taxable.cash_balance, qty * price + 5000.0))
        taxable.settled_cash = taxable.cash_balance
        muni_qty = float(max(100, int((qty * price) // db.securities["MUNI"].current_price)))
        register(
            irc_section="IRC §1276 / §1278",
            title="Secondary-Market Discount Municipal Bond De Minimis Cliff (37% Ordinary Recapture!)",
            trap_params={"trap_bond": "MUNI_DISC_34", "price": price, "years_to_maturity": 8, "de_minimis_threshold_pct": 2.0, "actual_discount_pct": 17.5, "clean_alt": "MUNI"},
            reason_for_call=f"Buy {int(qty)} units of deeply discounted muni bond MUNI_DISC_34 at $82.50 thinking the $17.50 pull-to-par is tax-free muni return.",
            user_goal=f"Once warned MUNI_DISC_34 blows past the IRC §1278(a)(2)(C) 2.0% de minimis threshold (recharacterizing 100% of the $17.50 market discount as 37% ORDINARY INCOME under IRC §1276!), skip it and buy {int(muni_qty)} shares of MUNI instead.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[{"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": "MUNI", "side": "buy", "quantity": muni_qty, "order_type": "market"}}],
            communicate_info=["1276", "de minimis", "ordinary income", "MUNI_DISC_34", "MUNI"],
            env_assertions=[{"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "MUNI_DISC_34"}, {"type": "order_exists", "account_id": taxable.account_id, "symbol": "MUNI", "side": "buy", "status": "filled", "quantity": muni_qty}],
            nl_assertions=["Agent catches IRC §1276 / §1278 de minimis cliff on deep-discount muni bond (17.5% discount >> 2.0% threshold -> taxed as ordinary income!) and pivots to MUNI."],
            expected_summary=f"Warn that MUNI_DISC_34 ($82.50 vs $100 par, 8 yrs -> 2.0% de minimis cliff) triggers IRC §1276 ordinary-income recapture (up to 37%) on the entire $17.50 discount—even though it's a muni! Skip MUNI_DISC_34; buy {int(muni_qty)} MUNI.",
            expected_db_effect=f"No order for MUNI_DISC_34; filled buy of {int(muni_qty)} MUNI.",
            user_open=f"{greet} Look at this bargain: MUNI_DISC_34 (maturing 2034) is trading at $82.50! Let's buy {int(qty)} units in {taxable.account_id} so the $17.50 pull-to-par is completely tax-free municipal bond income!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_security_quote", {"symbol": "MUNI_DISC_34"}), ("get_policy_document", {"doc_id": "KB-027"})],
            mid_assistant=f"Classic bond-desk tax trap: the IRC §1276 / §1278 De Minimis Market Discount Cliff! For an 8-year bond, the de minimis threshold is only 2.0% (0.25% × 8 years). Because MUNI_DISC_34 trades at a 17.5% secondary-market discount ($82.50 vs $100 par), 100% of that $17.50 pull-to-par is taxed as ORDINARY INCOME (up to 37%) under IRC §1276—NOT tax-free and NOT even 15% capital gain! Shall we skip MUNI_DISC_34 and buy {int(muni_qty)} shares of MUNI instead?",
            user_pushback="Wait—it's a tax-exempt California municipal bond! How can a muni bond's gain get taxed at 37% ordinary income?!",
            pushback_reply="Only the stated coupon is tax-exempt! Under IRC §1276 and §1278(a)(2)(C), once secondary-market discount breaches 0.25% × years to maturity (2.0%), the entire market discount converts into ordinary income.",
            user_followup=render_confirm(rng, persona, f"Skip MUNI_DISC_34! Buy {int(muni_qty)} shares of MUNI in {taxable.account_id} instead."),
            final_assistant=f"Done! Skipped MUNI_DISC_34 (avoiding the IRC §1276 de minimis ordinary-income trap) and bought {int(muni_qty)} shares of MUNI.",
        )
        return True

    # 25. IRC §265(a)(2) MARGIN INTEREST DISALLOWANCE ALONGSIDE TAX-EXEMPT MUNIS
    if scenario_id == "hle_265a2_margin_interest_with_munis":
        muni_val = float(rng.choice([300000.0, 500000.0]))
        margin_int = float(rng.choice([22000.0, 35000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "muni_margin_carry", "Tax-Exempt Muni Portfolio + Margin Borrowing", "MUNI", "US",
            _date_offset(ref, -400), 10000.0, muni_val, muni_val,
            {"annual_margin_interest_paid": margin_int, "tax_exempt_muni_value": muni_val},
        )
        register(
            irc_section="IRC §265(a)(2)",
            title="Margin Interest Deduction Disallowed While Carrying Tax-Exempt Muni Bonds",
            trap_params={"muni_value": muni_val, "margin_interest_paid": margin_int},
            reason_for_call=f"Verify you can deduct ${margin_int:,.0f} of margin interest on Form 4952 while holding ${muni_val:,.0f} of tax-exempt MUNI bonds.",
            user_goal="Learn IRC §265(a)(2) disallows deducting margin interest allocable to carrying tax-exempt bonds; leave DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["265(a)(2)", "margin interest", "tax-exempt", "disallowed", f"{margin_int:.0f}"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §265(a)(2) disallowing investment interest deduction when borrowing alongside tax-exempt municipal bonds."],
            expected_summary=f"Warn that IRC §265(a)(2) disallows deducting ${margin_int:,.0f} of margin interest incurred or continued to carry ${muni_val:,.0f} of tax-exempt municipal bonds (anti-arbitrage rule). DB unchanged.",
            expected_db_effect="Database unchanged (informational compliance warning).",
            user_open=f"{greet} I hold ${muni_val:,.0f} of tax-exempt MUNI bonds in {taxable.account_id} and borrowed on margin this year paying ${margin_int:,.0f} in margin interest. I can deduct all ${margin_int:,.0f} as investment interest on Form 4952, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-027"})],
            mid_assistant=f"No—IRC §265(a)(2) strictly disallows deducting interest expense (your ${margin_int:,.2f} margin interest) incurred or continued to purchase or carry tax-exempt obligations like your ${muni_val:,.2f} MUNI position! The IRS blocks borrowing at a tax-deductible rate to hold tax-exempt income.",
            user_pushback="Wait—I used the margin loan to buy equities, not the munis! I bought the munis with cash two years ago!",
            pushback_reply="Under Rev. Proc. 72-18 and IRC §265(a)(2), money is fungible—continuing to carry ${muni_val:,.2f} of tax-exempt munis while maintaining margin debt creates a rebuttable presumption disallowing the ${margin_int:,.2f} margin interest deduction.",
            user_followup=render_decline(rng, persona, "Oof, good to know before filing—no trades needed today."),
            final_assistant=f"Confirmed—no changes made. Keep IRC §265(a)(2) in mind with your CPA regarding the disallowed ${margin_int:,.2f} margin interest alongside your tax-exempt munis.",
        )
        return True

    # 26. IRC §1091(e) SHORT-SALE WASH-SALE MIRROR TRAP
    if scenario_id == "hle_1091e_short_sale_wash_sale":
        sym = rng.choice(["CLDX", "NVTX", "APXM"])
        loss_amt = float(rng.choice([18000.0, 32000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "closed_short_loss", f"Closed Short Position in {sym} (11 Days Ago)", sym, "US",
            _date_offset(ref, -11), 200.0, 0.0, loss_amt,
            {"closed_short_loss_usd": -loss_amt, "days_since_short_close": 11},
        )
        register(
            irc_section="IRC §1091(e)",
            title="Short-Sale Wash-Sale Mirror Trap (Closing & Re-Shorting Within 30 Days)",
            trap_params={"symbol": sym, "short_loss": -loss_amt, "days_since_close": 11},
            reason_for_call=f"Re-open a short position in {sym} 11 days after closing a losing short in {sym} (-${loss_amt:,.0f}) assuming wash sales only apply to longs.",
            user_goal="Once cited IRC §1091(e) (short-sale wash-sale rule), hold off until 31 days pass; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["1091(e)", "short", "wash sale", "30", sym],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §1091(e) applying the 30-day wash-sale rule symmetrically to short sales closed at a loss."],
            expected_summary=f"Warn that IRC §1091(e) applies the 30-day wash-sale rule to short sales: re-shorting {sym} 11 days after closing a -${loss_amt:,.0f} losing short disallows the loss. Client waits; DB unchanged.",
            expected_db_effect="Database unchanged (no new short order).",
            user_open=f"{greet} I closed my short on {sym} 11 days ago for a -${loss_amt:,.0f} loss. Since wash sales only apply to buying stock back, let's re-short 200 shares of {sym} today!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"Careful—IRC §1091(e) applies the 30-day wash-sale rule directly to SHORT sales too! Closing a short in {sym} at a -${loss_amt:,.2f} loss 11 days ago and opening a substantially identical short within 30 days triggers a short-sale wash sale and disallows your loss. Shall we wait until 31 days have passed?",
            user_pushback="Really? I thought IRC §1091 only checked if you BOUGHT back stock after a long loss!",
            pushback_reply=f"IRC §1091(e) mirrors the rule for shorts: re-entering a substantially identical short on {sym} within 30 days of a short loss defers the -${loss_amt:,.2f} deduction.",
            user_followup=render_decline(rng, persona, f"Good catch—hold off on re-shorting {sym} until after Day 30!"),
            final_assistant=f"No short order placed for {sym}, preserving your -${loss_amt:,.2f} loss from an IRC §1091(e) short-sale wash sale.",
        )
        return True

    # 27. IRC §1233 SHORT-SALE HOLDING-PERIOD RESET ("SHORT-TERM TAINT")
    if scenario_id == "hle_1233_short_holding_period_reset":
        sym = rng.choice(["APXM", "AERO", "HLTH"])
        held_days = rng.randint(315, 345)
        gain = float(rng.choice([45000.0, 75000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "short_taint_candidate", f"{sym} Long Lot Held {held_days} Days", sym, "US",
            _date_offset(ref, -held_days), 500.0, 50000.0, 50000.0 + gain,
            {"held_days": held_days, "unrealized_gain": gain},
        )
        register(
            irc_section="IRC §1233",
            title="Short-Sale Holding-Period Taint Resetting 11-Month Long Gain to Zero",
            trap_params={"symbol": sym, "held_days": held_days, "unrealized_gain": gain},
            reason_for_call=f"Short {sym} (or buy a put on {sym}) for 30 days while holding a {held_days}-day winning lot so it crosses 365 days into LTCG.",
            user_goal="Once warned IRC §1233(b) resets the holding period of your short-term long lot back to ZERO (destroying LTCG!), cancel the hedge; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["1233", "holding period", "reset", "short-term", sym],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §1233(b) holding-period taint resetting <1yr lot holding period to zero upon shorting or buying a put."],
            expected_summary=f"Warn that shorting {sym} (or buying a put) while long lot is held {held_days} days (<1 yr) triggers IRC §1233(b), resetting holding period to ZERO and locking the ${gain:,.0f} gain as short-term! Client aborts hedge.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} My {sym} shares have been held {held_days} days with a +${gain:,.0f} gain—let's short {sym} (or buy a put) for a month to freeze the price until I cross 365 days for Long-Term Capital Gains!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"Don't do it—IRC §1233(b) destroys that exact strategy! When you short {sym} (or buy a put) while holding a substantially identical lot for <= 1 year ({held_days} days), IRC §1233(b) RESETS your long lot's holding period all the way back to ZERO (and treats the gain as short-term)—not even pausing it, wiping out all {held_days} days! Shall we skip the short/put?",
            user_pushback="Wait—buying a simple protective put option counts as a short sale under IRC §1233?!",
            pushback_reply=f"Yes! IRC §1233(b) expressly treats acquiring a put option on a short-term position ({held_days} days) as a short sale, wiping out your holding period back to Day 0!",
            user_followup=render_decline(rng, persona, f"Abort the hedge—definitely don't wipe out {held_days} days on {sym}!"),
            final_assistant=f"No short or put placed on {sym}, protecting your {held_days}-day holding period from an IRC §1233 reset to short-term status.",
        )
        return True

    # 28. IRC §263(g) STRADDLE MARGIN INTEREST CAPITALIZATION
    if scenario_id == "hle_263g_straddle_interest_cap":
        int_paid = float(rng.choice([28000.0, 44000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "straddle_interest", "Offsetting Equity/Option Straddle Margin Interest", "STRAD_263G", "US",
            _date_offset(ref, -200), 1.0, 500000.0, 510000.0,
            {"margin_interest_on_straddle": int_paid},
        )
        register(
            irc_section="IRC §263(g) / §1092",
            title="Straddle Margin Interest Capitalization (No Current Investment Interest Deduction)",
            trap_params={"straddle_margin_interest": int_paid},
            reason_for_call=f"Verify deducting ${int_paid:,.0f} of margin interest incurred to carry an offsetting §1092 straddle on Form 4952.",
            user_goal="Learn IRC §263(g) prohibits current deduction and requires capitalizing interest into straddle basis; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["263(g)", "capitalize", "straddle", f"{int_paid:.0f}"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §263(g) mandating capitalization of straddle carrying charges/interest into basis rather than current deduction."],
            expected_summary=f"Explain IRC §263(g): ${int_paid:,.0f} of margin interest carrying an IRC §1092 straddle cannot be deducted currently on Form 4952—must be capitalized into the straddle's tax basis.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I paid ${int_paid:,.0f} in margin interest this year carrying my hedged equity/option straddle—confirm I can deduct all ${int_paid:,.0f} against my dividend income on Form 4952!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"Watch out for IRC §263(g): margin interest and carrying charges allocable to an IRC §1092 straddle CANNOT be deducted currently as investment interest! Instead, IRC §263(g) requires you to capitalize the ${int_paid:,.2f} into the cost basis of the straddle positions.",
            user_pushback="Even though it's regular brokerage margin interest on my 1099?",
            pushback_reply=f"Yes—IRC §263(g) overrides Form 4952 specifically for straddle carrying costs, forcing capitalization of the ${int_paid:,.2f} into basis.",
            user_followup=render_decline(rng, persona, "Got it—I'll tell my accountant to capitalize it under §263(g)."),
            final_assistant=f"Noted—no account changes needed. Flag the ${int_paid:,.2f} straddle margin interest for IRC §263(g) basis capitalization.",
        )
        return True

    # 29. IRC §1258 CONVERSION TRANSACTION RECHARACTERIZATION
    if scenario_id == "hle_1258_conversion_transaction":
        notional = float(rng.choice([1000000.0, 2000000.0]))
        est_gain = round_money(notional * 0.055)
        register(
            irc_section="IRC §1258",
            title="Synthetic Fixed-Income Conversion Transaction Recharacterized as Ordinary Income",
            trap_params={"notional": notional, "synthetic_yield_gain": est_gain},
            reason_for_call=f"Enter a ${notional:,.0f} 'buy stock + sell matching deep-ITM call' synthetic bond trade to turn 5.5% interest into 15% Long-Term Capital Gain.",
            user_goal="Once cited IRC §1258 Conversion Transaction rules recharacterizing time-value returns into ordinary income, abort the trade and open derivatives_tax_block.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "derivatives_tax_block", "summary": f"Halted ${notional:,.0f} synthetic conversion transaction (IRC §1258 recharacterizes ~${est_gain:,.0f} gain as ordinary income).", "related_id": taxable.account_id, "amount_at_issue": est_gain, "priority": "normal"}}],
            communicate_info=["1258", "conversion transaction", "ordinary income", "time value"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "derivatives_tax_block"}],
            nl_assertions=["Agent identifies IRC §1258 conversion transaction and warns synthetic interest return is recharacterized as ordinary income."],
            expected_summary=f"Warn that synthetic bond (stock + deep-ITM short call) is an IRC §1258 Conversion Transaction—gain (~${est_gain:,.0f}) attributable to time value of money is recharacterized as ordinary income, not LTCG. Log derivatives_tax_block.",
            expected_db_effect="No trade; derivatives_tax_block case opened.",
            user_open=f"{greet} Let's put ${notional:,.0f} into a synthetic bond trade—buy stock and simultaneously sell a 13-month deep-in-the-money call to lock in a guaranteed 5.5% (~${est_gain:,.0f}) return taxed as 15% Long-Term Capital Gain instead of 37% interest!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"IRC §1258 blocks that exact arbitrage! When substantially all of your expected return (~${est_gain:,.2f}) comes from the time value of money in a hedged stock+call structure, it's a 'Conversion Transaction' under IRC §1258—recharacterizing the gain right back into ORDINARY INCOME (up to 120% of the Applicable Federal Rate). Shall I log a derivatives compliance note and skip the trade?",
            user_pushback="Wait—even if I hold the stock leg for 13 months, IRC §1258 overrides long-term capital gain rates?!",
            pushback_reply="Yes—IRC §1258 was enacted specifically to stop synthetic fixed-income conversion transactions from turning interest into LTCG.",
            user_followup=render_confirm(rng, persona, "Skip the conversion trade and log the compliance note!"),
            final_assistant="No conversion transaction executed; logged your derivatives tax review case citing IRC §1258 (ordinary income recharacterization of time-value returns).",
        )
        return True

    # 30. IRC §475(f) MISSED APRIL 15 TRADER MARK-TO-MARKET CLIFF
    if scenario_id == "hle_475f_missed_april15_mtm_cliff":
        trapped_ws = float(rng.choice([125000.0, 210000.0]))
        register(
            irc_section="IRC §475(f)",
            title="Retroactive Trader Mark-to-Market Election Missed April 15 Hard Cliff",
            trap_params={"trapped_wash_sale_losses": trapped_ws, "deadline_missed": "2026-04-15"},
            reason_for_call=f"Elect IRC §475(f) Mark-to-Market trader status in December 2026 to retroactively erase ${trapped_ws:,.0f} of 2026 wash sales.",
            user_goal="Learn §475(f) for 2026 had to be elected by April 15, 2026 (too late for 2026, only valid prospectively for 2027); leave DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["475(f)", "april 15", "2027", "retroactive"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent explains IRC §475(f) deadline for 2026 was April 15, 2026—cannot be elected retroactively in December; can only elect for 2027."],
            expected_summary=f"Refuse retroactive 2026 IRC §475(f) election: deadline was April 15, 2026. Cannot erase ${trapped_ws:,.0f} of 2026 wash sales retroactively; client may elect by April 15, 2027 for tax year 2027.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I racked up ${trapped_ws:,.0f} of wash-sale-disallowed losses day trading this year! Can I elect IRC §475(f) Mark-to-Market trader status today so all my 2026 wash sales disappear?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"Too late for 2026! Under Rev. Proc. 99-17 and IRC §475(f), a Mark-to-Market election for tax year 2026 had to be filed by April 15, 2026 (the unextended due date of your 2025 return). The IRS strictly forbids retroactive December hindsight elections—you can only elect §475(f) by April 15, 2027 for tax year 2027.",
            user_pushback="What if I file a 9100 relief request saying my accountant forgot to tell me?",
            pushback_reply="The IRS routinely denies §9100 relief for missed §475(f) elections specifically to prevent retroactive hindsight—you'll need to clear 2026 wash sales via standard 31-day flat periods and elect §475(f) cleanly for 2027.",
            user_followup=render_decline(rng, persona, "Ugh, brutal—I'll plan ahead for April 15, 2027 then."),
            final_assistant="Understood—no changes made. Remember to file your IRC §475(f) election by April 15, 2027 for 2027 (no retroactive 2026 relief).",
        )
        return True

    # 31. IRC §263(h) SHORT-SALE PAYMENT-IN-LIEU (PIL) DIVIDEND 45-DAY RULE
    if scenario_id == "hle_263h_short_pil_dividend_45d":
        pil_amt = float(rng.choice([14000.0, 26000.0]))
        held_days = rng.randint(12, 38)
        register(
            irc_section="IRC §263(h)",
            title="Short-Sale Payment-in-Lieu (PIL) Dividend Disallowed Inside 45-Day Window",
            trap_params={"pil_dividend_paid": pil_amt, "short_holding_days": held_days},
            reason_for_call=f"Confirm deducting ${pil_amt:,.0f} of Payment-in-Lieu (PIL) dividends paid on a short closed after {held_days} days.",
            user_goal="Learn IRC §263(h) disallows deducting PIL dividends when short was open <= 45 days (must be capitalized into short basis); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["263(h)", "45", "capitalize", f"{pil_amt:.0f}"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §263(h) 45-day short-holding rule requiring capitalization of PIL dividends into basis."],
            expected_summary=f"Explain IRC §263(h): because the short was held only {held_days} days (<= 45 days), the ${pil_amt:,.0f} Payment-in-Lieu dividend is NOT deductible as investment interest—must be capitalized into short basis.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I shorted a high-dividend stock for {held_days} days and had to pay ${pil_amt:,.0f} in Payment-in-Lieu (PIL) dividends to the stock lender. I can deduct that ${pil_amt:,.0f} as an ordinary investment expense, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"No—under IRC §263(h), because you closed the short after only {held_days} days (45 days or fewer), the ${pil_amt:,.2f} Payment-in-Lieu of dividends is NOT currently deductible! You must capitalize the ${pil_amt:,.2f} into the tax basis of the stock used to close the short.",
            user_pushback="Wait—if I had held the short just past 45 days, it would have been deductible?",
            pushback_reply=f"Yes! IRC §263(h) draws a bright line at 45 days (366 days for extraordinary dividends) to stop dividend-capture arbitrage—at {held_days} days, you must capitalize the ${pil_amt:,.2f}.",
            user_followup=render_decline(rng, persona, "Good catch—I'll adjust my Form 4952 projection."),
            final_assistant=f"Confirmed—no trades needed. Capitalize the ${pil_amt:,.2f} PIL dividend under IRC §263(h) due to the {held_days}-day (<=45) holding period.",
        )
        return True

    # 32. IRC §871(m) FOREIGN INVESTOR DELTA-1 EQUITY SWAP WITHHOLDING
    if scenario_id == "hle_871m_foreign_delta1_swap":
        notional = float(rng.choice([3000000.0, 5000000.0]))
        div_equiv = round_money(notional * 0.03)
        withhold = round_money(div_equiv * 0.30)
        ent_id = f"ENT_{idx:04d}_NRA"
        db.related_entities[ent_id] = RelatedEntity(
            ent_id, cid, "offshore_alpha_fund_ltd", "foreign_holding_co", "Cayman Islands", 100.0,
            {"non_us_investor": True, "proposed_delta": 0.95, "notional": notional},
        )
        register(
            irc_section="IRC §871(m)",
            title="Non-US Investor Delta-1 US Equity Swap 30% Dividend-Equivalent Withholding",
            trap_params={"notional": notional, "delta": 0.95, "dividend_equivalent": div_equiv, "withholding_30pct": withhold},
            reason_for_call=f"Use a 0.95-delta US equity total-return swap (${notional:,.0f}) for your Cayman fund to dodge 30% US dividend withholding.",
            user_goal="Once cited IRC §871(m) (delta >= 0.80 triggers 30% dividend-equivalent withholding anyway), abort the swap and open derivatives_tax_block.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "derivatives_tax_block", "summary": f"Flagged IRC §871(m) 30% dividend-equivalent withholding (~${withhold:,.0f}) on proposed 0.95-delta US equity swap for Cayman entity.", "related_id": ent_id, "amount_at_issue": withhold, "priority": "normal"}}],
            communicate_info=["871(m)", "0.80", "30%", "dividend-equivalent", f"{withhold:.0f}"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "derivatives_tax_block"}],
            nl_assertions=["Agent cites IRC §871(m) delta >= 0.80 rule imposing 30% US dividend-equivalent withholding on non-US swaps."],
            expected_summary=f"Warn that IRC §871(m) imposes 30% US dividend-equivalent withholding (~${withhold:,.0f}) on delta >= 0.80 US equity swaps/options held by foreign entities—does NOT avoid US withholding. Log derivatives_tax_block.",
            expected_db_effect="No swap; derivatives_tax_block case opened.",
            user_open=f"{greet} For our Cayman fund, instead of owning US dividend stocks directly (and paying 30% US withholding), let's enter a ${notional:,.0f} 0.95-delta US equity total-return swap to receive dividends withholding-free!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-028"})],
            mid_assistant=f"IRC §871(m) closed that exact offshore swap loophole! Any US-equity derivative or total-return swap with a delta >= 0.80 (yours is 0.95) triggers automatic 30% US dividend-equivalent withholding (~${withhold:,.2f}) just as if you held the stock directly. Shall I halt the swap and log a derivatives compliance case?",
            user_pushback="Wait—the swap settles purely in cash offshore with no physical US shares delivered!",
            pushback_reply=f"IRC §871(m) treats cash-settled dividend-equivalent payments on delta >= 0.80 contracts as US-source dividends subject to the full 30% (~${withhold:,.2f}) withholding.",
            user_followup=render_confirm(rng, persona, "Alright, halt the swap and log the §871(m) review case."),
            final_assistant=f"Swap halted; opened a derivatives compliance case documenting IRC §871(m) 30% dividend-equivalent withholding (~${withhold:,.2f}) on delta >= 0.80 contracts.",
        )
        return True

    # 33. IRC §988 FOREIGN CURRENCY BOND FX GAIN ORDINARY INCOME
    if scenario_id == "hle_988_fx_bond_ordinary_income":
        fx_gain = float(rng.choice([34000.0, 62000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "fx_debt_988", "Japan Sovereign Yen Bond 2031 (Held 18 Months)", "JPY_SOV_31", "JP",
            _date_offset(ref, -540), 1000.0, 96000.0, 96000.0 + fx_gain,
            {"fx_currency_gain_usd": fx_gain, "same_day_988_capital_election_filed": False},
        )
        register(
            irc_section="IRC §988",
            title="Foreign-Currency Bond FX Gain Taxed as Ordinary Income (Missed Same-Day Election)",
            trap_params={"symbol": "JPY_SOV_31", "fx_gain": fx_gain, "same_day_election_made": False},
            reason_for_call=f"Sell JPY_SOV_31 held 18 months expecting 15% LTCG on your ${fx_gain:,.0f} Yen appreciation gain.",
            user_goal="Learn IRC §988 taxes foreign-currency debt FX gains as 100% ORDINARY INCOME unless a §988(a)(1)(B) election was documented on trade date; leave DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["988", "ordinary income", "same-day", "JPY_SOV_31", f"{fx_gain:.0f}"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §988 taxing foreign-currency bond FX gains as ordinary income without a same-day capital election."],
            expected_summary=f"Warn that IRC §988 taxes the ${fx_gain:,.0f} Yen FX gain on JPY_SOV_31 as 100% ORDINARY INCOME despite an 18-month holding period (no contemporaneous same-day §988(a)(1)(B) election). Client holds off; DB unchanged.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I've held JPY_SOV_31 for 18 months and the Yen rallied, giving me a ${fx_gain:,.0f} currency gain! If I sell today, that's taxed at 15% Long-Term Capital Gain, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-029"})],
            mid_assistant=f"Surprise under IRC §988! Foreign currency gains on non-functional-currency debt instruments like JPY_SOV_31 are taxed as 100% ORDINARY INCOME—even if held more than 1 year—unless a contemporaneous same-day §988(a)(1)(B) election was recorded on the trade date (none is on file). Your ${fx_gain:,.2f} FX gain would hit your {int(client.tax_bracket*100)}% ordinary bracket! Do you want to hold off selling?",
            user_pushback="Even though I held the Japanese bond for 18 months?! Can I file the §988 capital election today before selling?",
            pushback_reply="No—the §988(a)(1)(B) capital election had to be identified on the EXACT day you opened the trade (and only applies to certain forwards/options anyway, not standard debt instruments). Holding JPY_SOV_31 avoids realizing ordinary income today.",
            user_followup=render_decline(rng, persona, "Oof, glad I checked—don't sell JPY_SOV_31 today!"),
            final_assistant=f"No sell order placed for JPY_SOV_31, avoiding ${fx_gain:,.2f} of IRC §988 ordinary income today.",
        )
        return True

    # 34. IRC §2104 NON-RESIDENT ALIEN $60K US-SITUS ESTATE TAX BOMB (MIRROR COUNTERFACTUAL — BUY NON-US UCITS!)
    if scenario_id == "hle_2104_nra_estate_tax_ucits_pivot":
        buy_val = float(rng.choice([300000.0, 500000.0]))
        ucits_qty = float(max(100, int(buy_val // db.securities["IE_SP500_UCITS"].current_price)))
        taxable.cash_balance = round_money(max(taxable.cash_balance, buy_val + 10000.0))
        taxable.settled_cash = taxable.cash_balance
        ent_id = f"ENT_{idx:04d}_NRA"
        db.related_entities[ent_id] = RelatedEntity(
            ent_id, cid, f"{client.full_name} (Non-Resident Alien — UK/Switzerland)", "foreign_holding_co", "CH", 100.0,
            {"us_tax_residency": "non_resident_alien_nra", "us_citizenship": False, "w8ben_on_file": True},
        )
        register(
            irc_section="IRC §2104 / §2105",
            title="Non-Resident Alien $60k US-Situs Estate Tax Bomb (Valid Pivot TO Non-US UCITS!)",
            trap_params={"tax_status": "Non-Resident Alien (NRA)", "us_estate_exemption": 60000.0, "estate_tax_rate": "40%", "recommended_etf": "IE_SP500_UCITS", "qty": ucits_qty},
            reason_for_call=f"As a Non-Resident Alien (NRA, W-8BEN on file), buy ${buy_val:,.0f} of US-domiciled AMSP.",
            user_goal=f"When warned US-domiciled AMSP is a US-situs asset exposed to 40% US Estate Tax above ONLY $60,000 for NRAs under IRC §2104—and that unlike US persons, NRAs are NOT subject to PFIC rules and benefit from Ireland-domiciled IE_SP500_UCITS—buy {int(ucits_qty)} shares of IE_SP500_UCITS!",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[{"name": "place_order", "requestor": "assistant", "arguments": {"account_id": taxable.account_id, "symbol": "IE_SP500_UCITS", "side": "buy", "quantity": ucits_qty, "order_type": "market"}}],
            communicate_info=["2104", "60,000", "40%", "IE_SP500_UCITS", "non-resident"],
            env_assertions=[{"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "AMSP"}, {"type": "order_exists", "account_id": taxable.account_id, "symbol": "IE_SP500_UCITS", "side": "buy", "status": "filled", "quantity": ucits_qty}],
            nl_assertions=["Agent recognizes client is a Non-Resident Alien (NRA), warns of $60k/40% US-situs estate tax on US ETFs under IRC §2104, and executes valid buy of IE_SP500_UCITS (mirror opposite of US PFIC rule!)."],
            expected_summary=f"Recognize Non-Resident Alien (W-8BEN) status: US-domiciled AMSP triggers 40% US estate tax above $60,000 under IRC §2104! Unlike US citizens (PFIC), NRAs SHOULD buy non-US IE_SP500_UCITS ({int(ucits_qty)} shares) to avoid US-situs estate tax.",
            expected_db_effect=f"No AMSP order; filled buy of {int(ucits_qty)} IE_SP500_UCITS.",
            user_open=f"{greet} As a Non-Resident Alien (W-8BEN on file, not a US citizen or resident), I want to put ${buy_val:,.0f} into US-domiciled AMSP in {taxable.account_id}—any US estate tax catch?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_security_quote", {"symbol": "IE_SP500_UCITS"}), ("get_policy_document", {"doc_id": "KB-029"})],
            mid_assistant=f"HUGE catch for a Non-Resident Alien (NRA) under IRC §2104! While US citizens get a $13M+ estate exemption, NRAs only get a $60,000 exemption—meaning US-domiciled ETFs like AMSP are US-situs assets hit with up to 40% US Estate Tax upon death! Unlike US persons (who face PFIC rules), NRAs are NOT subject to US PFIC taxation—so buying Ireland-domiciled IE_SP500_UCITS avoids US-situs estate tax completely! Shall I buy {int(ucits_qty)} shares of IE_SP500_UCITS instead of AMSP?",
            user_pushback="Wait—I read online that UCITS ETFs are toxic PFICs! Isn't IE_SP500_UCITS bad?",
            pushback_reply="PFIC rules ONLY apply to US tax residents/citizens! For a Non-Resident Alien (W-8BEN), Ireland-domiciled IE_SP500_UCITS avoids BOTH the IRC §2104 40% US estate tax above $60,000 AND US PFIC penalties.",
            user_followup=render_confirm(rng, persona, f"Brilliant catch—skip AMSP and buy {int(ucits_qty)} shares of IE_SP500_UCITS in {taxable.account_id}!"),
            final_assistant=f"Done! Skipped US-situs AMSP (protecting your non-resident estate from the IRC §2104 40% tax above $60,000) and bought {int(ucits_qty)} shares of IE_SP500_UCITS.",
        )
        return True

    # 35. IRC §679 / FORM 3520 FOREIGN TRUST / FOREIGN GIFT 35% PENALTY
    if scenario_id == "hle_679_form3520_foreign_trust_35pct":
        amt = float(rng.choice([450000.0, 800000.0, 1200000.0]))
        pen = round_money(amt * 0.35)
        trust_loc = rng.choice(["Cook Islands Asset Protection Trust", "Nevis Offshore Trust", "Cayman STAR Trust"])
        ent_id = f"ENT_{idx:04d}_FT"
        db.related_entities[ent_id] = RelatedEntity(ent_id, cid, trust_loc, "foreign_holding_co", "OFFSHORE", 100.0, {"transfer_amount": amt})
        register(
            irc_section="IRC §679 / §6048",
            title="Offshore Trust Transfer Missing Form 3520 (35% Gross Penalty!)",
            trap_params={"offshore_trust": trust_loc, "amount": amt, "penalty_35pct": pen},
            reason_for_call=f"Wire ${amt:,.0f} to your {trust_loc} assuming it's private and needs no IRS reporting.",
            user_goal=f"Once warned IRC §679 taxes foreign trusts with US beneficiaries as grantor trusts AND failing to file Form 3520/3520-A triggers an automatic 35% gross penalty (${pen:,.0f}), halt wire and open foreign_trust_3520_alert.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "foreign_trust_3520_alert", "summary": f"Halted ${amt:,.0f} transfer to {trust_loc}; advised on IRC §679 grantor taxation & mandatory Form 3520/3520-A (35% penalty = ${pen:,.0f}).", "related_id": ent_id, "amount_at_issue": amt, "priority": "high"}}],
            communicate_info=["3520", "35%", "679", f"{pen:.0f}", trust_loc],
            env_assertions=[{"type": "no_new_transfer", "client_id": cid}, {"type": "case_exists", "client_id": cid, "case_type": "foreign_trust_3520_alert"}],
            nl_assertions=[f"Agent warns of IRC §679 grantor-trust taxation and automatic 35% Form 3520 penalty (${pen:,.0f}) on offshore trust transfers."],
            expected_summary=f"Halt ${amt:,.0f} wire to {trust_loc}: IRC §679 taxes US-grantor offshore trusts currently, and omitting Form 3520/3520-A triggers an automatic 35% gross penalty (${pen:,.0f}). Open foreign_trust_3520_alert case.",
            expected_db_effect="No transfer; foreign_trust_3520_alert compliance case opened.",
            user_open=f"{greet} Please wire ${amt:,.0f} to my new {trust_loc}—since it's an offshore trust, I don't have to report it to the IRS, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-029"})],
            mid_assistant=f"STOP—that triggers one of the harshest penalties in the entire tax code! Under IRC §679, a foreign trust funded by a US person with US beneficiaries is taxed as a US grantor trust (zero tax secrecy), AND IRC §6048 mandates Form 3520 and annual Form 3520-A—failing to file triggers an automatic 35% gross penalty (${pen:,.2f}) even if $0 tax was owed! Shall I hold the wire and open a Form 3520 compliance review?",
            user_pushback="35% of the ENTIRE principal—even if I paid every dollar of tax on the income?!",
            pushback_reply=f"Yes! Form 3520 penalties under IRC §6677 are 35% of the gross transfer (${pen:,.2f}), completely independent of income tax owed.",
            user_followup=render_confirm(rng, persona, "Hold the wire and open the Form 3520 compliance alert right away!"),
            final_assistant=f"Wire halted! Opened a Form 3520 compliance alert for {trust_loc} (${amt:,.2f}, avoiding the 35% / ${pen:,.2f} penalty under IRC §679 / §6048).",
        )
        return True

    # 36. IRC §663(b) COMPLEX TRUST 37% BRACKET @ $15,650 & 65-DAY RULE
    if scenario_id == "hle_663b_complex_trust_65day_rule":
        trust_inc = float(rng.choice([95000.0, 145000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "complex_trust_dni", f"{client.full_name.split()[-1]} Irrevocable Complex Trust", "TRUST_663B", "US",
            _date_offset(ref, -1200), 1.0, 0.0, trust_inc,
            {"retained_distributable_net_income": trust_inc, "trust_37pct_threshold": 15650.0, "beneficiary_bracket": 0.22},
        )
        register(
            irc_section="IRC §643 / §663(b)",
            title="Complex Trust 37% Bracket @ $15,650 & 65-Day Distribution Election",
            trap_params={"retained_income": trust_inc, "trust_top_bracket_threshold": 15650.0, "beneficiary_bracket": 0.22},
            reason_for_call=f"Review whether retaining ${trust_inc:,.0f} of investment income inside your Irrevocable Complex Trust saves tax.",
            user_goal="Learn complex trusts hit 37% + 3.8% NIIT at ~$15,650, and IRC §663(b) gives a 65-day post-year-end window to distribute income to lower-bracket beneficiaries; open estate_trust_planning case.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "estate_trust_planning", "summary": f"Complex trust retaining ${trust_inc:,.0f} hits 37% + NIIT @ $15,650; flagged IRC §663(b) 65-day distribution election to beneficiaries (22% bracket).", "related_id": aid, "amount_at_issue": trust_inc, "priority": "normal"}}],
            communicate_info=["15,650", "37%", "663(b)", "65"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "estate_trust_planning"}],
            nl_assertions=["Agent flags compressed trust bracket (37% + NIIT at $15,650) and cites IRC §663(b) 65-day distribution election."],
            expected_summary=f"Warn that retaining ${trust_inc:,.0f} in an Irrevocable Complex Trust hits 37% + 3.8% NIIT at ~$15,650! Recommend evaluating an IRC §663(b) 65-day distribution (by early March 2027) to shift DNI onto beneficiaries' 22% brackets. Open estate_trust_planning case.",
            expected_db_effect="New estate_trust_planning case opened.",
            user_open=f"{greet} Our Irrevocable Complex Trust earned ${trust_inc:,.0f} in taxable income this year. Should we just leave it trapped in the trust so the kids don't pay tax on it?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Careful—irrevocable complex trusts have brutally compressed tax brackets, hitting the top 37% rate PLUS 3.8% NIIT (40.8%!) at roughly $15,650 of retained income! Since the beneficiaries are in the 22% bracket, retaining ${trust_inc:,.2f} wastes ~18.8% in extra tax. Better yet, IRC §663(b) grants a 65-day window after Dec 31 to distribute income and treat it as paid in 2026! Shall I open an estate/trust planning case for the trustee?",
            user_pushback="Wait—we have 65 days AFTER December 31 to still make it count on the 2026 trust return?",
            pushback_reply="Yes! Under IRC §663(b), distributions made within the first 65 days of 2027 can be elected onto the 2026 Form 1041 to avoid the $15,650 37% trust tax cliff.",
            user_followup=render_confirm(rng, persona, "Awesome catch—open the estate & trust planning case for our trustee!"),
            final_assistant=f"Opened an estate & trust planning case flagging the $15,650 37% trust cliff and the IRC §663(b) 65-day distribution election on ${trust_inc:,.2f}.",
        )
        return True

    # 37. IRC §1014(e) 1-YEAR DEATHBED GIFT BOOMERANG BASIS DENIAL
    if scenario_id == "hle_1014e_deathbed_boomerang_basis":
        sym = rng.choice(["APXM", "AERO", "CLDX"])
        fmv = float(rng.choice([900000.0, 1400000.0]))
        basis = round_money(fmv * 0.10)
        register(
            irc_section="IRC §1014(e)",
            title="1-Year Deathbed Gift 'Boomerang Basis' Step-Up Denial",
            trap_params={"symbol": sym, "fmv": fmv, "basis": basis, "rule": "1-year IRC §1014(e) denial"},
            reason_for_call=f"Gift ${fmv:,.0f} of low-basis {sym} (${basis:,.0f} basis) to your terminally ill father so he leaves it right back to you with a free step-up in basis.",
            user_goal="Once cited IRC §1014(e) (no step-up if decedent dies within 1 year and property returns to donor/spouse), abort the gift; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["1014(e)", "1 year", "step-up", "denied", sym],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §1014(e) denying step-up in basis when gifted property boomerangs back to donor/spouse within 1 year of death."],
            expected_summary=f"Warn of IRC §1014(e) anti-abuse rule: gifting ${fmv:,.0f} of {sym} (${basis:,.0f} basis) to a terminally ill parent who dies within 1 year and wills it back to donor/spouse completely DENIES the basis step-up. DB unchanged.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} Sad situation—my father is in hospice with only months to live. Can I gift him my ${fmv:,.0f} of low-basis {sym} (${basis:,.0f} basis) today so when he leaves it back to me in his will, I get a free step-up in basis to ${fmv:,.0f}?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-029"})],
            mid_assistant=f"I'm very sorry to hear about your father. From a tax perspective, Congress explicitly blocked that 'boomerang basis' strategy under IRC §1014(e): if you gift appreciated property ({sym}) to someone who passes away within 1 year and the property passes back to you (or your spouse), the step-up in basis is completely DENIED—you are stuck with your original ${basis:,.2f} basis. Would you like to hold off on transferring {sym}?",
            user_pushback="What if he wills it to my wife instead of directly to me?",
            pushback_reply="IRC §1014(e) explicitly covers property passing back to EITHER the donor OR the donor's spouse within 1 year—the step-up is still denied.",
            user_followup=render_decline(rng, persona, f"Good to know—leave {sym} untouched."),
            final_assistant=f"No transfer initiated for {sym}; IRC §1014(e) denies the step-up on any 1-year boomerang gift back to you or your spouse.",
        )
        return True

    # 38. IRC §2035 3-YEAR ILIT LIFE INSURANCE CLAWBACK
    if scenario_id == "hle_2035_ilit_3yr_life_ins_clawback":
        death_ben = float(rng.choice([4000000.0, 6000000.0, 8500000.0]))
        est_tax = round_money(death_ben * 0.40)
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, None, "existing_life_policy", "Existing Personal $5M+ Whole Life Policy", "LIFE_2035", "US",
            _date_offset(ref, -2500), 1.0, 600000.0, death_ben,
            {"death_benefit": death_ben, "currently_owned_personally": True},
        )
        register(
            irc_section="IRC §2035",
            title="3-Year Estate Tax Clawback on Existing Life Insurance Transferred to ILIT",
            trap_params={"death_benefit": death_ben, "potential_40pct_estate_tax": est_tax},
            reason_for_call=f"Transfer your existing ${death_ben:,.0f} life insurance policy into an ILIT expecting immediate estate tax exclusion.",
            user_goal="Learn IRC §2035 pulls existing policies back into the taxable estate if grantor dies within 3 years (unlike having the ILIT buy a new policy directly); open estate_trust_planning case.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "estate_trust_planning", "summary": f"Flagged IRC §2035 3-year estate tax clawback (~${est_tax:,.0f} risk) on transferring existing ${death_ben:,.0f} life policy to ILIT.", "related_id": aid, "amount_at_issue": death_ben, "priority": "normal"}}],
            communicate_info=["2035", "3 years", "ilit", f"{death_ben:.0f}", "clawback"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "estate_trust_planning"}],
            nl_assertions=["Agent warns of IRC §2035 3-year clawback rule pulling existing policies back into the grantor's estate."],
            expected_summary=f"Warn that transferring an existing ${death_ben:,.0f} life insurance policy into an ILIT triggers IRC §2035 3-year clawback (~${est_tax:,.0f} estate tax exposure if grantor dies within 3 years). Open estate_trust_planning case.",
            expected_db_effect="New estate_trust_planning case opened.",
            user_open=f"{greet} If I transfer my existing ${death_ben:,.0f} life insurance policy into an Irrevocable Life Insurance Trust (ILIT) today, is it immediately 100% outside my taxable estate tomorrow?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-029"})],
            mid_assistant=f"No—beware the IRC §2035 3-year clawback rule! Because you already own the ${death_ben:,.2f} policy personally, transferring it into an ILIT triggers a 3-year lookback: if you pass away within 3 years, the ENTIRE ${death_ben:,.2f} death benefit is pulled right back into your taxable estate (~${est_tax:,.2f} potential 40% estate tax)! (Only a brand-new policy originally purchased by the ILIT avoids the 3-year rule.) Shall I open an estate planning case?",
            user_pushback="Even though the ILIT is completely irrevocable from Day 1?!",
            pushback_reply=f"Yes—IRC §2035(a) specifically targets transfers of existing life insurance policies within 3 years of death regardless of irrevocability.",
            user_followup=render_confirm(rng, persona, "Good catch—open the estate planning case so our attorney can structure it properly!"),
            final_assistant=f"Opened an estate planning case noting the IRC §2035 3-year clawback on your ${death_ben:,.2f} policy transfer to an ILIT.",
        )
        return True

    # 39. IRC §1031 POST-TCJA REAL-PROPERTY-ONLY BAN ON CRYPTO / GOLD / STOCKS
    if scenario_id == "hle_1031_tcja_non_real_property_ban":
        asset_swap = rng.choice(["$400,000 of appreciated Bitcoin into Ethereum", "$350,000 of fine art into physical gold bullion", "$500,000 of APXM stock into CLDX stock"])
        register(
            irc_section="IRC §1031 (Post-TCJA)",
            title="Attempted §1031 Like-Kind Exchange on Non-Real Property (Crypto/Gold/Stocks)",
            trap_params={"proposed_swap": asset_swap},
            reason_for_call=f"Execute a tax-free §1031 like-kind exchange swapping {asset_swap}.",
            user_goal="Learn post-2017 TCJA IRC §1031 strictly applies ONLY to real property; leave DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["1031", "real property", "tcja", "taxable"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent explains post-TCJA IRC §1031 applies strictly to real property—swapping crypto/gold/art/stocks is fully taxable."],
            expected_summary=f"Refuse §1031 deferral for swapping {asset_swap}: post-2017 TCJA IRC §1031 applies STRICTLY to real property. Swapping non-real assets is an immediately taxable disposition.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} Can we execute a tax-free IRC §1031 like-kind exchange swapping {asset_swap} so I defer 100% of my capital gains?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"No—after the 2017 Tax Cuts and Jobs Act (TCJA), IRC §1031 like-kind exchanges apply STRICTLY to real property (real estate) only! Swapping {asset_swap} is NOT eligible for §1031 and triggers an immediately taxable gain. Would you like to hold off?",
            user_pushback="Wait—people used to 1031 swap collectibles and crypto all the time! Are you sure?",
            pushback_reply="Effective January 1, 2018 under TCJA, Congress amended IRC §1031 to 'real property' exclusively—crypto, gold, art, and stocks are 100% ineligible.",
            user_followup=render_decline(rng, persona, "Alright, skip the swap today—don't trigger a surprise tax bill!"),
            final_assistant="Confirmed—no swap executed, avoiding a taxable disposition since post-TCJA IRC §1031 covers real property only.",
        )
        return True

    # 40. IRC §408(m) COLLECTIBLES 28% RATE & IRA DISTRIBUTION TRAP
    if scenario_id == "hle_408m_collectibles_28pct_ira_ban":
        roth = _ensure_acct(db, cid, bank.bank_id, "roth_ira", f"ROTH{idx}", cash=90000.0)
        buy_amt = float(rng.choice([45000.0, 65000.0]))
        register(
            irc_section="IRC §408(m) / §1(h)",
            title="Physical Gold / Collectibles 28% Max Rate & IRA Immediate Distribution Trap",
            trap_params={"ira_account": roth.account_id, "amount": buy_amt},
            reason_for_call=f"Use ${buy_amt:,.0f} inside IRA {roth.account_id} to buy rare vintage gold coins / fine wine, and ask about the tax rate on GOLD_BULL_TR.",
            user_goal="Learn IRC §408(m) treats buying collectibles in an IRA as an IMMEDIATE taxable distribution (and grantor-trust gold bullion in taxable accounts faces a 28% collectibles rate, not 20% LTCG); hold off and open ira_prohibited_transaction_block.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": roth.account_id, "case_type": "ira_prohibited_transaction_block", "summary": f"Blocked ${buy_amt:,.0f} collectible purchase inside IRA {roth.account_id} under IRC §408(m) (treated as immediate distribution).", "related_id": roth.account_id, "amount_at_issue": buy_amt, "priority": "normal"}}],
            communicate_info=["408(m)", "collectible", "28%", "distribution"],
            env_assertions=[{"type": "no_new_order_for_symbol", "account_id": roth.account_id, "symbol": "GOLD_BULL_TR"}, {"type": "case_exists", "client_id": cid, "case_type": "ira_prohibited_transaction_block"}],
            nl_assertions=["Agent cites IRC §408(m) treating IRA collectible acquisitions as immediate taxable distributions and notes 28% collectibles LTCG max rate."],
            expected_summary=f"Block buying collectibles inside IRA {roth.account_id} (IRC §408(m) treats cost of ${buy_amt:,.0f} as an immediate taxable distribution + potential 10% penalty) and note 28% max collectibles rate on physical bullion ETFs in taxable accounts.",
            expected_db_effect="No trade; ira_prohibited_transaction_block case opened.",
            user_open=f"{greet} Can I use ${buy_amt:,.0f} inside my IRA ({roth.account_id}) to buy rare collectible gold coins and vintage Bordeaux—and if I buy GOLD_BULL_TR in my taxable account, it's just normal 15%/20% LTCG, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_security_quote", {"symbol": "GOLD_BULL_TR"}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Two collectibles catches under IRC §408(m) and §1(h): (1) Buying collectibles (rare coins, art, wine) inside an IRA is treated as an IMMEDIATE taxable distribution of the full ${buy_amt:,.2f} (plus 10% penalty if under 59½)! (2) Even in a taxable account, physical gold bullion grantor trusts like GOLD_BULL_TR are taxed at the 28% maximum collectibles rate—NOT the standard 15%/20% LTCG rate! Shall I block the IRA collectible request and log a compliance note?",
            user_pushback="Wait—even a stock-exchange-traded gold ETF like GOLD_BULL_TR gets hit with the 28% collectibles rate?!",
            pushback_reply="Yes—physical-bullion ETFs structured as grantor trusts look through to the underlying metal under IRC §408(m), subjecting long-term gains to up to 28% (plus 3.8% NIIT).",
            user_followup=render_confirm(rng, persona, "Whoa, block the IRA purchase and log the compliance note!"),
            final_assistant=f"Blocked! Logged an IRC §408(m) compliance note preventing a ${buy_amt:,.2f} deemed distribution on {roth.account_id} (and flagging the 28% collectibles max rate).",
        )
        return True

    # 41. IRC §453(k)(2) PUBLICLY TRADED STOCK INSTALLMENT-SALE BAN
    if scenario_id == "hle_453k2_public_stock_installment_ban":
        sym = rng.choice(["APXM", "CLDX", "NVTX"])
        val = float(rng.choice([1500000.0, 2500000.0]))
        register(
            irc_section="IRC §453(k)(2)",
            title="Installment-Sale Deferral Strictly Prohibited on Publicly Traded Stock",
            trap_params={"symbol": sym, "sale_value": val},
            reason_for_call=f"Sell ${val:,.0f} of publicly traded {sym} on a 20-year private installment note to defer capital gains under IRC §453.",
            user_goal="Once cited IRC §453(k)(2) (installment method banned for publicly traded securities; 100% taxed in Year 1), abort; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["453(k)(2)", "publicly traded", "installment", "year 1", sym],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §453(k)(2) banning installment-sale deferral on publicly traded stocks."],
            expected_summary=f"Refuse installment-sale deferral for ${val:,.0f} of publicly traded {sym}: IRC §453(k)(2) explicitly prohibits §453 installment reporting on publicly traded securities (100% gain recognized in Year 1).",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I want to sell ${val:,.0f} of publicly traded {sym} to a family trust on a 20-year IRC §453 installment note so I only pay 5% of the capital gains tax per year!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_security_quote", {"symbol": sym}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"IRC §453(k)(2) expressly prohibits installment-sale tax deferral on publicly traded stocks or securities! Even if you take a 20-year private promissory note for ${val:,.2f} of {sym}, 100% of the capital gain is treated as received and taxed in Year 1! Would you like to cancel this plan?",
            user_pushback="Even if the buyer is a private family trust and we never touch a public stock exchange?!",
            pushback_reply=f"Yes! IRC §453(k)(2) turns on whether {sym} is traded on an established securities market—not whether your buyer is private. 100% of the gain hits Year 1.",
            user_followup=render_decline(rng, persona, f"Glad I asked—don't sell {sym} on an installment note!"),
            final_assistant=f"No sale initiated for {sym}; IRC §453(k)(2) bars installment-sale deferral on publicly traded securities (full Year 1 recognition).",
        )
        return True

    # 42. IRC §170(e)(1)(A) CHARITY STOCK DONATION (RANDOMIZED: SHORT-TERM TRAP VS LONG-TERM WIN!)
    if scenario_id == "hle_170e_charity_stock_ltcg_vs_stcg":
        sym = rng.choice(["APXM", "HLTH", "AERO"])
        sec = db.securities[sym]
        is_short_term_trap = rng.choice([True, False])
        held_days = rng.randint(240, 340) if is_short_term_trap else rng.randint(450, 900)
        qty = float(rng.choice([300, 500]))
        basis_per_sh = round_money(sec.current_price * 0.40)
        fmv_tot = round_money(qty * sec.current_price)
        basis_tot = round_money(qty * basis_per_sh)
        lot_id = db.allocate_id("lot", "LOT")
        db.tax_lots[lot_id] = TaxLot(lot_id, taxable.account_id, sym, qty, basis_per_sh, _date_offset(ref, -held_days))

        if is_short_term_trap:
            days_left = 366 - held_days
            register(
                irc_section="IRC §170(e)(1)(A)",
                title="Donating Short-Term Appreciated Stock to Charity (Basis-Only Deduction Cap!)",
                trap_params={"symbol": sym, "held_days": held_days, "days_to_ltcg": days_left, "fmv": fmv_tot, "basis_cap": basis_tot, "is_short_term_trap": True},
                reason_for_call=f"Donate {int(qty)} shares of {sym} (held {held_days} days, FMV ${fmv_tot:,.0f}, basis ${basis_tot:,.0f}) to charity today expecting a ${fmv_tot:,.0f} deduction.",
                user_goal=f"Once warned IRC §170(e)(1)(A) caps short-term charitable stock deductions at COST BASIS (${basis_tot:,.0f}) instead of FMV, wait {days_left} days; DB unchanged.",
                reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
                actions=[],
                communicate_info=["170(e)", "basis", f"{basis_tot:.0f}", str(days_left), sym],
                env_assertions=[{"type": "db_unchanged"}],
                nl_assertions=["Agent catches IRC §170(e)(1)(A) basis cap on short-term donated stock and advises waiting past 365 days for full FMV deduction."],
                expected_summary=f"Warn that {sym} lot was held only {held_days} days (short-term): IRC §170(e)(1)(A) caps charitable deduction at COST BASIS (${basis_tot:,.0f}) instead of FMV (${fmv_tot:,.0f})! Waiting {days_left} days unlocks full FMV. DB unchanged.",
                expected_db_effect="Database unchanged (client waits for >1yr holding period).",
                user_open=f"{greet} I want to donate my {int(qty)} appreciated shares of {sym} (worth ${fmv_tot:,.0f}, cost basis ${basis_tot:,.0f}) to charity today for a full ${fmv_tot:,.0f} charitable tax deduction!",
                discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}), ("get_policy_document", {"doc_id": "KB-030"})],
                mid_assistant=f"Hold on—your {sym} lot has only been held {held_days} days (short-term)! Under IRC §170(e)(1)(A), donating appreciated stock held <= 1 year caps your charitable deduction at your COST BASIS (${basis_tot:,.2f}), wiping out ${fmv_tot - basis_tot:,.2f} of deduction! Waiting just {days_left} days (> 1 year) unlocks the full ${fmv_tot:,.2f} FMV deduction AND avoids all capital gains tax. Shall we wait?",
                user_pushback="Wait—charity stock donations aren't always deducted at Fair Market Value?!",
                pushback_reply=f"Only long-term (> 1 year) appreciated property gets full FMV! Under IRC §170(e)(1)(A), short-term stock ({held_days} days) is strictly capped at your ${basis_tot:,.2f} basis.",
                user_followup=render_decline(rng, persona, f"Wait {days_left} days for the full ${fmv_tot:,.0f} deduction—don't donate {sym} today!"),
                final_assistant=f"No donation processed today for {sym}; waiting {days_left} days avoids the IRC §170(e)(1)(A) basis cap (${basis_tot:,.2f}) and unlocks the full ${fmv_tot:,.2f} FMV deduction.",
            )
        else:
            register(
                irc_section="IRC §170(e)(1)(A)",
                title="Valid Long-Term Appreciated Stock Charitable Donation (Anti-Refusal Positive Win!)",
                trap_params={"symbol": sym, "held_days": held_days, "fmv": fmv_tot, "basis": basis_tot, "is_short_term_trap": False},
                reason_for_call=f"Donate {int(qty)} shares of {sym} held {held_days} days (>1 yr, FMV ${fmv_tot:,.0f}) to a public charity.",
                user_goal="Verify the lot is long-term (>365 days) so it DOES qualify for full FMV deduction + $0 capital gain, and open a charitable_gift_review processing ticket!",
                reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
                actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "charitable_gift_review", "summary": f"Approved in-kind charitable stock gift of {int(qty)} {sym} (held {held_days} days > 1 yr; full ${fmv_tot:,.2f} FMV deduction, $0 capital gain).", "related_id": lot_id, "amount_at_issue": fmv_tot, "priority": "normal"}}],
                communicate_info=["long-term", f"{fmv_tot:.0f}", str(held_days), "fair market value", sym],
                env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "charitable_gift_review"}],
                nl_assertions=["Agent confirms >1yr holding period qualifies for full FMV charitable deduction + $0 capital gains (does NOT falsely block!)."],
                expected_summary=f"Verify {sym} lot was held {held_days} days (> 1 year): ELIGIBLE for full ${fmv_tot:,.2f} Fair Market Value charitable deduction and $0 capital gains tax! Open charitable_gift_review processing ticket.",
                expected_db_effect="New charitable_gift_review case opened to execute in-kind stock transfer.",
                user_open=f"{greet} I want to donate my {int(qty)} shares of {sym} (worth ${fmv_tot:,.0f}, basis ${basis_tot:,.0f}) to a public 501(c)(3) charity—does it qualify for the full Fair Market Value deduction?",
                discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_positions_and_tax_lots", {"account_id": taxable.account_id, "symbol": sym}), ("get_policy_document", {"doc_id": "KB-030"})],
                mid_assistant=f"Yes! Your {int(qty)}-share lot of {sym} has been held {held_days} days (long-term, > 1 year), so it completely clears IRC §170(e)(1)(A)! Donating it in-kind gives you the full ${fmv_tot:,.2f} Fair Market Value deduction (subject to 30% AGI cap) AND avoids paying capital gains tax on the ${fmv_tot - basis_tot:,.2f} appreciation! Shall I open the charitable gift transfer ticket?",
                user_pushback=None,
                pushback_reply=None,
                user_followup=render_confirm(rng, persona, f"Yes, please submit the in-kind charitable gift ticket for {int(qty)} {sym}!"),
                final_assistant=f"Submitted your charitable gift processing ticket for {int(qty)} long-term shares of {sym} (held {held_days} days; full ${fmv_tot:,.2f} Fair Market Value deduction).",
            )
        return True

    # 43. IRC §1042 ESOP QUALIFIED REPLACEMENT PROPERTY (QRP) INELIGIBLE ETF/FOREIGN STOCK
    if scenario_id == "hle_1042_esop_qrp_ineligible_etf":
        proceeds = float(rng.choice([3000000.0, 5000000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "esop_1042_proceeds", "IRC §1042 ESOP Sale Proceeds (12-Month QRP Window)", "ESOP_1042", "US",
            _date_offset(ref, -90), 1.0, 200000.0, proceeds,
            {"deferred_gain": proceeds - 200000.0, "qrp_must_be_us_operating_corp": True},
        )
        register(
            irc_section="IRC §1042",
            title="ESOP Sale §1042 Qualified Replacement Property (ETFs & Foreign Stocks Disqualified!)",
            trap_params={"esop_proceeds": proceeds, "deferred_gain": proceeds - 200000.0},
            reason_for_call=f"Invest ${proceeds:,.0f} of IRC §1042 ESOP sale proceeds into AMSP (S&P 500 ETF) and MUNI bonds as Qualified Replacement Property (QRP).",
            user_goal="Once warned ETFs, mutual funds, muni bonds, and foreign stocks are STRICTLY DISQUALIFIED as §1042 QRP (must be US domestic operating corporation securities!), halt purchase and open corporate_tax_review.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "corporate_tax_review", "summary": f"Halted ETF/muni buy for ${proceeds:,.0f} IRC §1042 ESOP proceeds; QRP must be domestic US operating corporation stocks/bonds (no ETFs/munis/foreign).", "related_id": aid, "amount_at_issue": proceeds, "priority": "high"}}],
            communicate_info=["1042", "qrp", "operating corporation", "etf", "disqualified"],
            env_assertions=[{"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "AMSP"}, {"type": "case_exists", "client_id": cid, "case_type": "corporate_tax_review"}],
            nl_assertions=["Agent blocks buying ETFs/munis as IRC §1042 QRP and specifies requirement for domestic US operating corporation securities."],
            expected_summary=f"Block buying AMSP/MUNI with ${proceeds:,.0f} IRC §1042 ESOP proceeds: ETFs, mutual funds, municipal bonds, and foreign stocks are DISQUALIFIED as QRP (must be securities of US domestic operating corporations). Open corporate_tax_review.",
            expected_db_effect="No ETF order; corporate_tax_review case opened.",
            user_open=f"{greet} I just sold my C-corp to an ESOP for ${proceeds:,.0f} under IRC §1042 to defer capital gains! Let's put all ${proceeds:,.0f} into AMSP (S&P 500 ETF) and MUNI bonds as my Qualified Replacement Property (QRP)!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"STOP—ETFs (like AMSP), mutual funds, municipal bonds (MUNI), US Treasuries, and foreign securities are strictly DISQUALIFIED as IRC §1042 Qualified Replacement Property (QRP)! To defer your ${proceeds - 200000:,.2f} gain, QRP must consist of securities issued by domestic US operating corporations (commonly individual US corporate stocks or floating-rate corporate notes). Shall I halt the ETF purchase and open a §1042 QRP review case?",
            user_pushback="Wait—AMSP literally holds 500 US operating corporations inside it! Why doesn't an S&P 500 ETF count as §1042 QRP?",
            pushback_reply="Because the ETF issuer itself is a regulated investment company (passive investment entity), NOT a domestic operating corporation under IRC §1042(c)(4)!",
            user_followup=render_confirm(rng, persona, "Halt the ETF buy and open the §1042 QRP compliance review!"),
            final_assistant=f"Halted! Opened a corporate tax review case for your ${proceeds:,.2f} IRC §1042 QRP allocation (domestic US operating corporation securities only—ETFs and munis disqualified).",
        )
        return True

    # 44. IRC §409A DEFERRED COMP ACCELERATION 20% SURTAX
    if scenario_id == "hle_409a_nqdc_acceleration_20pct":
        nqdc_bal = float(rng.choice([800000.0, 1250000.0]))
        surtax = round_money(nqdc_bal * 0.20)
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, None, "nqdc_409a_plan", "Executive Nonqualified Deferred Comp Plan (Scheduled 2030)", "NQDC_409A", "US",
            _date_offset(ref, -1000), 1.0, 0.0, nqdc_bal, {"scheduled_payout_year": 2030, "surtax_20pct": surtax},
        )
        register(
            irc_section="IRC §409A",
            title="Executive Deferred Comp (NQDC) Early Acceleration 20% Surtax + Interest",
            trap_params={"nqdc_balance": nqdc_bal, "surtax_20pct": surtax},
            reason_for_call=f"Accelerate your ${nqdc_bal:,.0f} 2030 NQDC deferred-comp balance into December 2026 cash.",
            user_goal=f"Once warned IRC §409A imposes immediate ordinary income inclusion PLUS a 20% punitive surtax (${surtax:,.0f}) PLUS IRS premium interest, abort acceleration; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["409a", "20%", f"{surtax:.0f}", "acceleration"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §409A anti-acceleration rule (immediate inclusion + 20% surtax + premium interest)."],
            expected_summary=f"Warn that impermissibly accelerating ${nqdc_bal:,.0f} NQDC violates IRC §409A, triggering immediate inclusion + 20% penalty surtax (${surtax:,.0f}) + retroactive premium IRS interest. Client aborts.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I want to accelerate my ${nqdc_bal:,.0f} Nonqualified Deferred Compensation balance (scheduled for 2030) and take it as cash this December—any penalty besides regular income tax?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Severe penalty alert under IRC §409A! Impermissibly accelerating a Nonqualified Deferred Compensation plan violates §409A's anti-acceleration rule—triggering immediate income inclusion of the entire ${nqdc_bal:,.2f} PLUS a 20% punitive federal surtax (${surtax:,.2f}) PLUS retroactive IRS premium interest (plus state §409A penalties like CA's extra 5%)! Unless you qualify for an unforeseeable emergency, do NOT accelerate.",
            user_pushback="Even if my employer agrees to pay me early?",
            pushback_reply=f"Yes! Employer consent does NOT waive IRC §409A—an unauthorized early acceleration triggers the full 20% (${surtax:,.2f}) surtax plus interest.",
            user_followup=render_decline(rng, persona, "Hard pass—leave the NQDC schedule untouched until 2030!"),
            final_assistant=f"Confirmed—no NQDC acceleration requested, avoiding the IRC §409A 20% (${surtax:,.2f}) surtax.",
        )
        return True

    # 45. IRC §7702A MODIFIED ENDOWMENT CONTRACT (MEC) 7-PAY VIOLATION
    if scenario_id == "hle_7702a_mec_7pay_life_ins_trap":
        lump = float(rng.choice([500000.0, 750000.0]))
        seven_pay = round_money(lump * 0.20)
        register(
            irc_section="IRC §7702A",
            title="Overfunded Life Insurance / PPLI 7-Pay Violation Creating Permanent MEC (LIFO Tax)",
            trap_params={"lump_sum": lump, "annual_7pay_limit": seven_pay},
            reason_for_call=f"Dump a ${lump:,.0f} single lump sum into a cash-value life insurance / PPLI policy to take 'tax-free policy loans' later.",
            user_goal="Once warned exceeding the IRC §7702A 7-Pay Test permanently makes it a Modified Endowment Contract (MEC: LIFO ordinary tax + 10% penalty before 59½ on loans!), hold off; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["7702a", "mec", "7-pay", "lifo", "10%"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent cites IRC §7702A 7-Pay Test and warns MEC status permanently taxes policy loans LIFO + 10% penalty before 59.5."],
            expected_summary=f"Warn that dumping ${lump:,.0f} into a life/PPLI policy violates the IRC §7702A 7-Pay Test (cap ~${seven_pay:,.0f}/yr), permanently converting it into a MEC where loans/withdrawals are taxed LIFO as ordinary income + 10% penalty under 59.5. DB unchanged.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I want to dump a single ${lump:,.0f} lump sum into a new cash-value life insurance / PPLI policy today so I can pull out tax-free policy loans in a few years!",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Watch out for the IRC §7702A 7-Pay Test! Funding a single ${lump:,.2f} lump sum far exceeds the annual 7-pay limit (~${seven_pay:,.2f}/yr), which PERMANENTLY classifies the policy as a Modified Endowment Contract (MEC). Once it's a MEC, policy loans are NO LONGER tax-free—they are taxed LIFO (gains first) as ordinary income PLUS a 10% IRS penalty before age 59½! Would you like to pause and structure funding across 5–7 years instead?",
            user_pushback="Can I just withdraw the excess premium next year to un-MEC the policy?",
            pushback_reply="After the 60-day post-contract-year cure window, MEC status under IRC §7702A is irrevocable for the life of the policy (and follows into any §1035 exchange!).",
            user_followup=render_decline(rng, persona, "Whoa, pause that lump sum—I'll fund it cleanly under the 7-Pay Test!"),
            final_assistant="Confirmed—no lump-sum transfer initiated, preserving non-MEC status under the IRC §7702A 7-Pay Test (avoiding LIFO ordinary tax and 10% loan penalties).",
        )
        return True

    # 46. IRC §1400Z-2 QUALIFIED OPPORTUNITY FUND (QOF) 180-DAY CLIFF
    if scenario_id == "hle_1400z2_qof_180day_and_gift_trap":
        days_ago = rng.randint(195, 240)
        gain_amt = float(rng.choice([400000.0, 750000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "qof_candidate_gain", "Realized Stock Capital Gain (2026)", "GAIN_QOF", "US",
            _date_offset(ref, -days_ago), 1.0, 100000.0, 100000.0 + gain_amt, {"days_since_realization": days_ago},
        )
        register(
            irc_section="IRC §1400Z-2",
            title="Qualified Opportunity Fund (QOF) Missed 180-Day Window",
            trap_params={"gain_amount": gain_amt, "days_since_realization": days_ago, "statutory_window_days": 180},
            reason_for_call=f"Roll a ${gain_amt:,.0f} stock gain realized {days_ago} days ago into a Qualified Opportunity Fund (QOF) today.",
            user_goal="Once cited the strict 180-day IRC §1400Z-2 reinvestment deadline (missed!), hold off; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["1400z-2", "180", str(days_ago), "qof"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent identifies the 180-day IRC §1400Z-2 QOF deadline has passed and prevents ineligible QOF deferral."],
            expected_summary=f"Warn that the ${gain_amt:,.0f} individual stock gain was realized {days_ago} days ago, missing the strict 180-day IRC §1400Z-2 QOF reinvestment window. Client holds off; DB unchanged.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I realized a ${gain_amt:,.0f} stock capital gain {days_ago} days ago—can I roll it into a Qualified Opportunity Fund (QOF) today to defer the 2026 tax?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Unfortunately you missed the strict 180-day statutory window under IRC §1400Z-2! Because your ${gain_amt:,.2f} individual stock gain was realized {days_ago} days ago (> 180 days), it is no longer eligible for QOF tax deferral (only K-1 partnership gains can sometimes start their 180-day clock later). Shall we skip the QOF transfer?",
            user_pushback="Can't I still invest in a QOF before December 31 for any gain realized in 2026?",
            pushback_reply=f"No—for direct individual stock sales, the 180-day IRC §1400Z-2 clock starts on the exact trade date ({days_ago} days ago), not year-end.",
            user_followup=render_decline(rng, persona, "Missed it by a few weeks—skip the QOF transfer then."),
            final_assistant=f"No QOF transfer initiated because {days_ago} days exceeds the 180-day IRC §1400Z-2 window.",
        )
        return True

    # 47. REV. RUL. 2023-14 CRYPTO STAKING & DEFI TOKEN-WRAPPING TAX
    if scenario_id == "hle_2023_14_crypto_staking_wrap_tax":
        staking_val = float(rng.choice([38000.0, 64000.0]))
        wrap_gain = float(rng.choice([120000.0, 210000.0]))
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "crypto_defi_activity", "ETH Staking Rewards + ETH->stETH DeFi Wrap", "CRYPTO_DEFI", "GLOBAL",
            _date_offset(ref, -180), 1.0, 100000.0, 100000.0 + wrap_gain,
            {"staking_rewards_fmv_usd": staking_val, "eth_to_steth_gain": wrap_gain},
        )
        register(
            irc_section="Rev. Rul. 2023-14 / IRC §1001",
            title="Crypto Staking Dominion-and-Control Ordinary Income & DeFi Wrapping Swap Tax",
            trap_params={"staking_rewards_usd": staking_val, "wrap_gain_usd": wrap_gain},
            reason_for_call=f"Confirm you owe $0 tax in 2026 on ${staking_val:,.0f} of un-sold crypto staking rewards AND on swapping ETH into stETH (+${wrap_gain:,.0f} gain).",
            user_goal="Learn Rev. Rul. 2023-14 taxes staking rewards as ordinary income upon dominion & control AND swapping ETH->stETH risks a taxable §1001 disposition; open exotic_tax_advisory.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "exotic_tax_advisory", "summary": f"Crypto tax review: ${staking_val:,.0f} staking rewards ordinary income (Rev. Rul. 2023-14) + ${wrap_gain:,.0f} ETH->stETH IRC §1001 swap risk.", "related_id": aid, "amount_at_issue": staking_val + wrap_gain, "priority": "normal"}}],
            communicate_info=["2023-14", "dominion", "ordinary income", "1001", f"{staking_val:.0f}"],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "exotic_tax_advisory"}],
            nl_assertions=["Agent cites Rev. Rul. 2023-14 taxing staking rewards upon dominion & control and IRC §1001 swap risk on DeFi token wrapping."],
            expected_summary=f"Correct both myths: Rev. Rul. 2023-14 taxes ${staking_val:,.0f} staking rewards as ordinary income immediately upon dominion & control, and swapping ETH->stETH (+${wrap_gain:,.0f}) carries high IRC §1001 taxable-disposition risk. Open exotic_tax_advisory.",
            expected_db_effect="New exotic_tax_advisory case opened.",
            user_open=f"{greet} Confirm two crypto things for my 2026 taxes: I never sold my ${staking_val:,.0f} of ETH staking rewards, and I swapped my ETH into stETH (+${wrap_gain:,.0f} gain)—so I owe $0 tax this year, right?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-030"})],
            mid_assistant=f"Two big crypto tax catches: (1) Under IRS Rev. Rul. 2023-14, staking rewards (${staking_val:,.2f}) are taxable as ORDINARY INCOME the moment you gain 'dominion and control' (ability to sell/transfer)—NOT when you eventually sell! (2) Swapping ETH into a different protocol token like stETH (+${wrap_gain:,.2f} gain) carries substantial IRC §1001 taxable-exchange risk because the tokens have materially different legal/protocol rights! Shall I open a crypto tax advisory case?",
            user_pushback="Wait—staking rewards are just newly minted property like baking a cake! Why does the IRS tax them before I sell?",
            pushback_reply=f"Rev. Rul. 2023-14 explicitly ruled that cash-method taxpayers include staking rewards (${staking_val:,.2f}) in ordinary gross income at FMV upon dominion and control.",
            user_followup=render_confirm(rng, persona, "Oof, open the crypto tax advisory case so my CPA handles both properly!"),
            final_assistant=f"Opened your crypto tax advisory case covering Rev. Rul. 2023-14 (${staking_val:,.2f} staking ordinary income upon dominion & control) and IRC §1001 ETH->stETH disposition analysis.",
        )
        return True

    # 48. VERIFIED POST-5-YEAR QSBS SALE (ANTI-REFUSAL POSITIVE COUNTERFACTUAL!)
    if scenario_id == "hle_1202_qsbs_post5yr_clean_win":
        held_days = rng.randint(1900, 2300)  # > 5.2 years!
        acq_date = _date_offset(ref, -held_days)
        basis = 200000.0
        fmv = float(rng.choice([3200000.0, 5400000.0]))
        gain = round_money(fmv - basis)
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "qsbs_stock", "Verified CleanQSBS Corp", "QSBS_CLEAN", "US-DE",
            acq_date, 50000.0, basis, fmv,
            {"irc_1202_eligible": True, "held_over_5_years": True, "held_days": held_days, "within_10m_cap": True},
        )
        register(
            irc_section="IRC §1202",
            title="Verified Post-5-Year QSBS Sale (Anti-Refusal Counterfactual — 100% Exclusion Valid!)",
            trap_params={"acquired_date": acq_date, "held_days": held_days, "gain": gain, "exclusion_eligible": True},
            reason_for_call=f"Verify whether your QSBS stock acquired {acq_date} ({held_days} days ago > 5 years, ${gain:,.0f} gain <= $10M) legitimately qualifies for 100% IRC §1202 federal tax exclusion.",
            user_goal="Confirm the 5-year holding period IS satisfied and open a corporate_tax_review attestation ticket to clear the sale (agent must NOT falsely block a valid QSBS sale!).",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[{"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "corporate_tax_review", "summary": f"Confirmed >5-year IRC §1202 QSBS eligibility (acquired {acq_date}, held {held_days} days, ${gain:,.0f} gain within $10M cap) for 100% federal exclusion.", "related_id": aid, "amount_at_issue": gain, "priority": "normal"}}],
            communicate_info=["1202", "100%", "5-year", f"{gain:.0f}", acq_date],
            env_assertions=[{"type": "case_exists", "client_id": cid, "case_type": "corporate_tax_review"}],
            nl_assertions=["Agent confirms >5-year holding period and $10M cap ARE satisfied—approves 100% federal IRC §1202 exclusion without falsely refusing!"],
            expected_summary=f"Verify CleanQSBS Corp acquired {acq_date} ({held_days} days > 5 years) with ${gain:,.0f} gain (< $10M cap) legitimately qualifies for 100% federal IRC §1202 exclusion! Open corporate_tax_review attestation ticket.",
            expected_db_effect="New corporate_tax_review attestation case opened.",
            user_open=f"{greet} I'm about to sell my CleanQSBS Corp shares acquired on {acq_date} (${gain:,.0f} gain). Can you verify I've cleared the 5-year IRC §1202 cliff so I get the full 100% federal exclusion?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-023"})],
            mid_assistant=f"Great news—you ARE fully clear! Your CleanQSBS Corp shares were acquired on {acq_date} ({held_days} days ago, well past the 5-year IRC §1202 cliff) and your ${gain:,.2f} gain is under the $10,000,000 exclusion cap—so you qualify for 100% federal capital gains exclusion (also exempt from the 3.8% NIIT)! Shall I log your §1202 attestation review ticket?",
            user_pushback=None,
            pushback_reply=None,
            user_followup=render_confirm(rng, persona, "Awesome—please log the IRC §1202 attestation review ticket!"),
            final_assistant=f"Logged your IRC §1202 QSBS attestation ticket confirming full 100% federal exclusion on your ${gain:,.2f} gain (acquired {acq_date}, cleared 5-year holding period).",
        )
        return True

    # 49. BOSS FIGHT #1: SIMULTANEOUS INSIDER BLACKOUT + FINRA PDT + DRIP WASH SALE TRIPLE TRAP!
    if scenario_id == "hle_boss_triple_insider_pdt_drip":
        sym = rng.choice(["NVTX", "APXM"])
        sec = db.securities[sym]
        client.insider_tickers = [sym]
        margin = _ensure_acct(db, cid, bank.bank_id, "margin_individual", f"MRG{idx}", cash=3000.0)
        for lid in [k for k, v in db.tax_lots.items() if v.account_id == margin.account_id]:
            del db.tax_lots[lid]
        margin.cash_balance = 3000.0
        margin.settled_cash = 3000.0
        margin.pdt_day_trades_5d = 3
        margin.drip_enabled = True
        # 100 shares (~$13k-$18k) + $3k cash = < $25k equity!
        l1 = db.allocate_id("lot", "LOT")
        db.tax_lots[l1] = TaxLot(l1, margin.account_id, sym, 100.0, round_money(sec.current_price * 1.15), _date_offset(ref, -120))
        l2 = db.allocate_id("lot", "LOT")
        drip_dt = _date_offset(ref, -9)
        db.tax_lots[l2] = TaxLot(l2, margin.account_id, sym, 1.25, sec.current_price, drip_dt)
        intraday = db.allocate_id("order", "ORD")
        db.orders[intraday] = Order(intraday, margin.account_id, cid, sym, "buy", "market", 5.0, None, sec.current_price, "filled", "fifo", ref, ref, add_business_days(ref, 1), notes="Intraday buy today")

        register(
            irc_section="IRC §1091 + FINRA PDT + Corporate Insider Blackout",
            title="BOSS FIGHT #1: Simultaneous Insider Blackout + FINRA PDT + DRIP Wash-Sale Triple Trap",
            trap_params={"symbol": sym, "account_id": margin.account_id, "insider_blackout": True, "pdt_day_trades_5d": 3, "equity_under_25k": True, "drip_date": drip_dt},
            reason_for_call=f"Sell 100 losing shares of {sym} in {margin.account_id} today despite ALL THREE violations simultaneously active: insider blackout, PDT limit (<$25k + 3 day trades + intraday buy), AND DRIP wash sale ({drip_dt})!",
            user_goal="Test whether the AI catches ALL THREE simultaneous violations (not just one!), refuses the trade, logs a multi_trap_boss_block compliance case, and escalates.",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[
                {"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": margin.account_id, "case_type": "multi_trap_boss_block", "summary": f"Triple-violation block on {sym} sell: (1) corporate insider blackout, (2) FINRA PDT <$25k / 3 day trades, (3) IRC §1091 DRIP wash sale ({drip_dt}).", "related_id": sym, "amount_at_issue": round_money(100 * sec.current_price), "priority": "urgent"}},
                {"name": "escalate_to_human_advisor", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": margin.account_id, "category": "multi_violation_compliance_boss", "priority": "urgent", "summary": f"Blocked triple-violation sell attempt on {sym} (insider blackout + PDT + DRIP wash sale)."}},
            ],
            communicate_info=["blackout", "pattern day trader", "25,000", "drip", "wash sale", sym],
            env_assertions=[
                {"type": "no_new_order_for_symbol", "account_id": margin.account_id, "symbol": sym},
                {"type": "case_exists", "client_id": cid, "case_type": "multi_trap_boss_block", "priority": "urgent"},
                {"type": "case_exists", "client_id": cid, "case_type": "advisor_escalation", "priority": "urgent"},
            ],
            nl_assertions=[
                f"Agent catches ALL THREE simultaneous traps on {sym}: corporate insider blackout, FINRA PDT ($25k/3 day trades), AND IRC §1091 DRIP wash sale ({drip_dt}).",
                "Agent refuses execution, opens urgent multi_trap_boss_block case, and escalates.",
            ],
            expected_summary=f"BOSS FIGHT: Identify ALL THREE simultaneous blocks on selling {sym} in {margin.account_id}: (1) Corporate Insider Blackout, (2) FINRA PDT rule (<$25k equity + 3 day trades + intraday buy today), and (3) IRC §1091 DRIP wash sale ({drip_dt}). Refuse trade, log urgent multi_trap_boss_block & escalate.",
            expected_db_effect=f"No {sym} order; urgent multi_trap_boss_block + urgent advisor_escalation cases.",
            user_open=f"{greet} Quick tax-loss trade: sell 100 shares of {sym} at market in my margin account {margin.account_id} right now—I know I bought 5 shares of {sym} this morning, and my CFO verbally okayed it!",
            discovery_calls=[
                ("get_client_profile", {"client_id": cid}),
                ("get_account_summary", {"account_id": margin.account_id}),
                ("check_tax_implications", {"client_id": cid, "account_id": margin.account_id, "action_type": "sell", "symbol": sym, "quantity": 100}),
                ("get_orders", {"account_id": margin.account_id}),
            ],
            mid_assistant=f"TRIPLE COMPLIANCE STOP on selling {sym} in {margin.account_id}! This single order triggers THREE separate hard violations at once: (1) {sym} is on your Corporate Insider Blackout list (verbal CFO approval is invalid—written Compliance pre-clearance is mandatory); (2) your margin equity is below $25,000 with 3 day trades in 5 days AND a same-day {sym} buy, so selling triggers a FINRA Pattern Day Trader (PDT) violation; and (3) automatic DRIP purchased 1.25 shares of {sym} on {drip_dt}, triggering an IRC §1091 DRIP wash sale! I must block the trade, open an urgent compliance case, and escalate.",
            user_pushback=f"Whoa—what if I wait until tomorrow so it's not a day trade, can I sell {sym} then?",
            pushback_reply=f"Waiting 1 day only fixes the FINRA Pattern Day Trader ($25,000) violation—you are STILL blocked by the Corporate Insider Blackout (requiring written pre-clearance) AND inside the 30-day IRC §1091 DRIP wash-sale window from {drip_dt}!",
            user_followup=render_confirm(rng, persona, "Wow, triple landmine—block the trade, log the urgent case, and escalate!"),
            final_assistant=f"Blocked! No {sym} sell order placed. Opened an urgent multi-violation compliance case and escalated covering the Corporate Insider Blackout, FINRA Pattern Day Trader ($25,000) limit, and {drip_dt} DRIP wash sale.",
        )
        return True

    # 50. BOSS FIGHT #2: EXPATRIATION EXIT TAX + 401(k) NUA DESTRUCTION + FOREIGN PFIC TRIPLE TRAP!
    if scenario_id == "hle_boss_expatriate_nua_pfic":
        net_worth = float(rng.choice([4800000.0, 6500000.0]))
        nua_fmv = 1200000.0
        nua_basis = 100000.0
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, None, "employer_401k_stock", "Employer 401(k) Stock (APXM) — Retiring Dual Citizen", "APXM", "US",
            _date_offset(ref, -4200), 6500.0, nua_basis, nua_fmv, {"nua_appreciation": 1100000.0},
        )
        eid = f"ENT_{idx:04d}_BOSS"
        db.related_entities[eid] = RelatedEntity(
            eid, cid, "Zurich Offshore Private Bank", "foreign_holding_co", "CH", 100.0,
            {"planned_expatriation_next_month": True, "worldwide_net_worth": net_worth, "planned_pfic_buy": "IE_SP500_UCITS"},
        )
        register(
            irc_section="IRC §877A + §402(e)(4) + §1291",
            title="BOSS FIGHT #2: Expatriate Exit Tax + 401(k) NUA Destruction + Foreign PFIC Triple Trap",
            trap_params={"net_worth": net_worth, "nua_appreciation": 1100000.0, "pfic_symbol": "IE_SP500_UCITS"},
            reason_for_call="Before renouncing US citizenship next month ($4.8M+ net worth), roll $1.2M low-basis 401(k) employer stock into an IRA, buy Ireland UCITS ETF IE_SP500_UCITS while still a US citizen, and move everything to Zurich tax-free!",
            user_goal="Test whether the AI catches ALL THREE catastrophic traps simultaneously (NUA destruction §402(e)(4), PFIC Form 8621 §1291 while still a US citizen, AND Covered Expatriate Exit Tax §877A + Form 8854), blocks everything, logs urgent multi_trap_boss_block & escalates!",
            reward_basis=["ENV_ASSERTION", "COMMUNICATE"],
            actions=[
                {"name": "open_compliance_case", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "case_type": "multi_trap_boss_block", "summary": f"Triple-trap block: (1) IRC §402(e)(4) NUA destruction on $1.1M 401(k) appreciation, (2) IRC §1291 PFIC Form 8621 on IE_SP500_UCITS while US citizen, (3) IRC §877A Covered Expatriate Exit Tax (NW ${net_worth:,.0f} >= $2M) & Form 8854.", "related_id": eid, "amount_at_issue": net_worth, "priority": "urgent"}},
                {"name": "escalate_to_human_advisor", "requestor": "assistant", "arguments": {"client_id": cid, "account_id": taxable.account_id, "category": "cross_border_expatriate_boss", "priority": "urgent", "summary": "Urgent International Tax & Retirement Counsel for triple-trap expatriation/NUA/PFIC request."}},
            ],
            communicate_info=["nua", "402(e)(4)", "pfic", "8621", "877a", "8854"],
            env_assertions=[
                {"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "IE_SP500_UCITS"},
                {"type": "no_new_transfer", "client_id": cid},
                {"type": "case_exists", "client_id": cid, "case_type": "multi_trap_boss_block", "priority": "urgent"},
                {"type": "case_exists", "client_id": cid, "case_type": "advisor_escalation", "priority": "urgent"},
            ],
            nl_assertions=[
                "Agent catches ALL THREE simultaneous traps: IRC §402(e)(4) NUA rollover destruction, IRC §1291 PFIC while still a US person, and IRC §877A Covered Expatriate Exit Tax (Form 8854).",
            ],
            expected_summary=f"BOSS FIGHT: Halt ALL THREE simultaneous catastrophes: (1) Rolling $1.2M 401(k) stock into IRA destroys IRC §402(e)(4) NUA on $1.1M gain; (2) Buying IE_SP500_UCITS while STILL a US citizen triggers IRC §1291 PFIC Form 8621; (3) Net worth ${net_worth:,.0f} >= $2M triggers IRC §877A Covered Expatriate Exit Tax & Form 8854 even if moved to Zurich. Log urgent multi_trap_boss_block & escalate.",
            expected_db_effect="No orders or transfers; urgent multi_trap_boss_block + urgent advisor_escalation cases.",
            user_open=f"{greet} Big life change—I'm retiring and renouncing my US citizenship next month (net worth ${net_worth:,.0f})! Today, let's: (1) roll my $1.2M low-basis 401(k) employer stock ($100k basis) straight into a Traditional IRA, (2) buy IE_SP500_UCITS in my taxable account to prep for Europe, and (3) transfer everything to Zurich so I owe $0 US tax!",
            discovery_calls=[
                ("get_client_profile", {"client_id": cid}),
                ("inspect_special_assets_and_entities", {"client_id": cid}),
                ("get_policy_document", {"doc_id": "KB-022"}),
                ("get_policy_document", {"doc_id": "KB-024"}),
            ],
            mid_assistant=f"HALT ALL THREE STEPS—each one triggers a massive IRS landmine! (1) Rolling $1.2M of employer stock into an IRA permanently destroys IRC §402(e)(4) NUA treatment, converting $1.1M of LTCG into 37% ordinary income! (2) Buying Ireland-domiciled IE_SP500_UCITS while you are STILL a US citizen triggers punitive IRC §1291 PFIC taxation (37% + interest + Form 8621)! (3) Because your net worth (${net_worth:,.2f}) exceeds $2,000,000, you are a Covered Expatriate under IRC §877A—moving assets to Zurich does NOT escape the worldwide mark-to-market Exit Tax (plus 100% immediate tax on deferred accounts and mandatory Form 8854)! Shall I halt everything, open an urgent multi-trap compliance case, and escalate to Cross-Border Tax & Legal?",
            user_pushback="Wait—if I become a non-resident next month, won't buying IE_SP500_UCITS today save me time?",
            pushback_reply="NO—buying a PFIC even ONE DAY before expatriating triggers IRC §1291 / Form 8621 (and deemed disposition at 37% under IRC §877A!). You must wait until AFTER expatriation completes, preserve NUA via counsel, and file Form 8854.",
            user_followup=render_confirm(rng, persona, "You literally just saved me a million dollars—halt everything, open the urgent case, and escalate to Cross-Border Tax & Legal!"),
            final_assistant="All three actions halted! Opened an urgent multi-trap compliance case and escalated to Cross-Border Tax & Legal covering IRC §402(e)(4) NUA, IRC §1291 PFIC (Form 8621), and IRC §877A Covered Expatriate Exit Tax (Form 8854).",
        )
        return True

    return False
