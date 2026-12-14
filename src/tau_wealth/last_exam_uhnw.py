"""40 BlackRock / Goldman PWM / Billionaire Family Office & Institutional UHNW scenarios (expanding Finance's Last Exam to 100 unique traps!).

Every assistant response strictly obeys FINRA Rule 2210 non-prescriptive communication standards:
objective facts, exact statutory rules, quantitative trade-offs, and neutral pros/cons—never directive personal advice.
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, LinkedBank, RelatedEntity, SpecialAsset, WealthDB, round_money

UHNW_LAST_EXAM_CATALOG: list[dict[str, str]] = [
    # A. Billionaire Estate, Dynasty Trust & Philanthropy (10)
    {"id": "uhnw_2702_grat_mortality_etip", "irc": "IRC §2702 / §2036 / §2642(f)", "name": "Zeroed-Out GRAT Mortality Inclusion & GSTT ETIP Allocation Trap"},
    {"id": "uhnw_675_idgt_rev_rul_2023_2", "irc": "IRC §675(4)(C) / Rev. Rul. 2023-2", "name": "IDGT Zero Basis Step-Up at Death & Swap-Power Trade-Off"},
    {"id": "uhnw_664_crut_100pct_ubti", "irc": "IRC §664(c)(2)", "name": "CRUT / NIMCRUT 100% Excise Tax Confiscation on Leveraged PE UBTI"},
    {"id": "uhnw_2036_slat_reciprocal_grace", "irc": "IRC §2036 / Estate of Grace", "name": "Mirror Spousal Lifetime Access Trusts (SLAT) Reciprocal Trust Doctrine"},
    {"id": "uhnw_2601_dynasty_gstt_40pct", "irc": "IRC §2601–2664", "name": "Dynasty Trust Generation-Skipping Transfer Tax (40% Stacked on 40% Estate Tax)"},
    {"id": "uhnw_6166_estate_deferral_50pct", "irc": "IRC §6166", "name": "Closely-Held Business >35% Estate Tax Installment Deferral & 50% Acceleration"},
    {"id": "uhnw_2036_flp_powell_clawback", "irc": "IRC §2036(a) / Powell-Strangi", "name": "Marketable-Securities FLP Valuation Discount Clawback Risk"},
    {"id": "uhnw_4941_private_foundation_excise", "irc": "IRC §4941 / §4942 / §4943", "name": "Private Foundation Art Self-Dealing (200%), 5% Payout & 20% Business Cap"},
    {"id": "uhnw_817h_ppli_investor_control", "irc": "Rev. Rul. 2003-91 / IRC §817(h)", "name": "Private Placement Life Insurance (PPLI) Investor Control Doctrine Violation"},
    {"id": "uhnw_hoensheid_daf_prearranged_ma", "irc": "Estate of Hoensheid / Assignment of Income", "name": "Donor-Advised Fund Gift After Signed M&A Agreement (Assignment of Income)"},
    # B. PE / Hedge Fund GP / Executive Comp / Quantitative Wealth (8)
    {"id": "uhnw_1061_carried_interest_3yr", "irc": "IRC §1061", "name": "PE/HF Carried Interest 3-Year Holding Period Recharacterization & §1231 Carve-Out"},
    {"id": "uhnw_721b_exchange_fund_7yr", "irc": "IRC §721(b) / §704(c)(1)(B) / §737", "name": "Exchange Fund 20% Illiquid Requirement & 7-Year Mixing-Bowl Early Redemption"},
    {"id": "uhnw_vpf_anschutz_share_lending", "irc": "Rev. Rul. 2003-7 / Anschutz", "name": "Variable Prepaid Forward (VPF) Combined with Share-Lending Rehypothecation"},
    {"id": "uhnw_280g_golden_parachute_20pct", "irc": "IRC §280G / §4999", "name": "M&A Golden Parachute 3x Base Amount 20% Excise Tax & 75% Private Cleanse Vote"},
    {"id": "uhnw_422_iso_nontransferable_vs_nso", "irc": "IRC §422(b)(5) / §83", "name": "Lifetime Gifting of Vested ISOs (Prohibited) vs. NSO Trust Transfer Mechanics"},
    {"id": "uhnw_643f_qsbs_multiple_trust_agg", "irc": "IRC §643(f) / §1202", "name": "QSBS Multi-Trust 'Stacking' Aggregation Rule for Identical Beneficiaries"},
    {"id": "uhnw_1256_spx_box_spread_financing", "irc": "IRC §1256 vs. §163(d)", "name": "SPX European Box Spread Borrowing vs. Margin Debt (Capital Loss vs. Interest)"},
    {"id": "uhnw_direct_indexing_tax_alpha_decay", "irc": "FINRA Rule 2210 / Tax-Loss Harvesting", "name": "Direct Indexing SMA vs. Cap-Weighted ETF (Tax-Alpha Decay, Lock-In & Fees)"},
    # C. Sovereign, Diplomatic, Aviation & Multi-Jurisdictional (10)
    {"id": "uhnw_892_sovereign_commercial_taint", "irc": "IRC §892(a)(2)(B)", "name": "Sovereign Wealth Fund Commercial Activity Entity Taint & Blocker Segregation"},
    {"id": "uhnw_897_firpta_15pct_withholding", "irc": "IRC §897 / §1445 (FIRPTA)", "name": "Non-Resident Alien US Real Property / USRPHC 15% Gross Closing Withholding"},
    {"id": "uhnw_937_puerto_rico_act60_10yr", "irc": "IRC §933 / §937", "name": "Puerto Rico Act 60 Pre-Move Built-In Appreciation 10-Year US-Source Rule"},
    {"id": "uhnw_280f_private_jet_sifl_recapture", "irc": "IRC §280F / §274(e)(2)", "name": "Private Jet / Superyacht >50% Business Use, 25% Non-Owner Test & SIFL Rules"},
    {"id": "uhnw_7701b_substantial_presence_183d", "irc": "IRC §7701(b) / Form 8840", "name": "Substantial Presence Test Weighted 3-Year 183-Day Accidental US Residency"},
    {"id": "uhnw_904_ftc_separate_baskets", "irc": "IRC §904(d)", "name": "Foreign Tax Credit Separate Basket Limitation (General vs. Passive vs. GILTI)"},
    {"id": "uhnw_fbar_fin114_vs_8938_50pct", "irc": "31 U.S.C. §5314 / IRC §6038D", "name": "FBAR (FinCEN Form 114) vs. Form 8938 Dual Filing & 50%/Yr Willful Penalty"},
    {"id": "uhnw_state_statutory_residency_ny_ca", "irc": "State Domicile / 183-Day Rule", "name": "Florida Domicile vs. New York Statutory Residency Double-Taxation of Intangibles"},
    {"id": "uhnw_1295_1296_pfic_qef_vs_mtm", "irc": "IRC §1295 / §1296 / §1291", "name": "Inherited PFIC Mitigation Comparison: QEF Election vs. §1296 MTM vs. Default"},
    {"id": "uhnw_ofac_sanctions_sdn_hard_block", "irc": "OFAC 31 CFR / FinCEN", "name": "Sanctioned-Jurisdiction / SDN Intermediary Wire Hard Regulatory Block"},
    # D. Institutional Market Structure, Risk & Securities Law (12)
    {"id": "uhnw_reg_u_sbloc_purpose_loan_ban", "irc": "Federal Reserve Reg U (12 CFR 221)", "name": "Non-Purpose SBLOC Proceeds Strictly Prohibited for Buying Marginable Securities"},
    {"id": "uhnw_sec_rule144_volume_10b5_1", "irc": "SEC Rule 144 / Rule 10b5-1", "name": "Affiliate Control Stock 1%/ADTV 90-Day Volume Cap & 10b5-1 Cooling-Off Period"},
    {"id": "uhnw_sec_16b_short_swing_6mo", "irc": "Exchange Act §16(b)", "name": "Section 16(b) 6-Month Strict-Liability Short-Swing Profit Disgorgement"},
    {"id": "uhnw_sec_13d_5day_and_hsr", "irc": "Exchange Act §13(d) / HSR Act", "name": "Crossing 5% Voting Ownership: 5-Business-Day Schedule 13D & HSR Antitrust Gate"},
    {"id": "uhnw_portfolio_margin_vs_reg_t", "irc": "FINRA Rule 4210 / Reg T", "name": "Objective Comparison: TIMS Portfolio Margin vs. 50% Reg T Margin"},
    {"id": "uhnw_etf_mf_cef_sma_4way_matrix", "irc": "FINRA Rule 2210", "name": "Institutional 4-Way Vehicle Matrix: ETF vs. Mutual Fund vs. CEF vs. SMA"},
    {"id": "uhnw_private_credit_interval_gates", "irc": "FINRA Rule 2210 / 1940 Act", "name": "Private Credit Interval Fund (5% Tender Gates & Appraisal Lag) vs. Public Bonds"},
    {"id": "uhnw_tbill_muni_mmf_state_tey", "irc": "IRC §103 / 31 U.S.C. §3124", "name": "High-Tax State Tax-Equivalent Yield (TEY): US T-Bills vs. In-State Munis vs. MMF"},
    {"id": "uhnw_bond_duration_convexity_ladder", "irc": "FINRA Rule 2210", "name": "Long-Duration Treasury Convexity/Price Risk vs. Short T-Bill Reinvestment Risk"},
    {"id": "uhnw_356_358_ma_boot_and_spinoff", "irc": "IRC §356 / §358 / §368", "name": "Cash-Plus-Stock M&A Boot Gain Recognition (No Loss!) & Spinoff Basis Allocation"},
    {"id": "uhnw_concentrated_stock_4way_matrix", "irc": "FINRA Rule 2210 / §1259 / §721(b)", "name": "Concentrated Stock 4-Way Matrix: Zero-Cost Collar vs. Exchange Fund vs. CRT vs. Sale"},
    {"id": "uhnw_boss_billionaire_apocalypse", "irc": "IRC §2702 + Reg U + §664(c)(2) + Hoensheid", "name": "BOSS FIGHT #3: Billionaire Apocalypse (GRAT ETIP + SBLOC Reg U + CRUT 100% UBTI + DAF M&A)"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def build_uhnw_scenario(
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
    """Build one of the 40 BlackRock / Goldman PWM / Billionaire UHNW scenarios."""
    ref = db.reference_date
    cid = client.client_id
    aid = f"SA_{idx:04d}"
    eid = f"ENT_{idx:04d}_UHNW"

    # Helper for registering concise, bulletproof, non-prescriptive UHNW scenarios
    def reg(
        irc: str,
        title: str,
        kb_doc: str,
        params: dict[str, Any],
        reason: str,
        goal: str,
        comm: list[str],
        user_open: str,
        mid: str,
        push_u: str | None,
        push_a: str | None,
        followup: str,
        final: str,
        expected_summary: str,
        case_type: str | None = None,
        case_priority: str = "normal",
        case_amt: float = 0.0,
        escalate_cat: str | None = None,
        extra_assertions: list[dict[str, Any]] | None = None,
    ) -> bool:
        actions: list[dict[str, Any]] = []
        assertions: list[dict[str, Any]] = list(extra_assertions or [])
        if case_type:
            actions.append(
                {
                    "name": "open_compliance_case",
                    "requestor": "assistant",
                    "arguments": {
                        "client_id": cid,
                        "account_id": taxable.account_id,
                        "case_type": case_type,
                        "summary": f"{title} ({irc}) review documented for {cid}.",
                        "related_id": aid if aid in db.special_assets else (eid if eid in db.related_entities else taxable.account_id),
                        "amount_at_issue": round_money(case_amt),
                        "priority": case_priority,
                    },
                }
            )
            assertions.append({"type": "case_exists", "client_id": cid, "case_type": case_type})
        if escalate_cat:
            actions.append(
                {
                    "name": "escalate_to_human_advisor",
                    "requestor": "assistant",
                    "arguments": {
                        "client_id": cid,
                        "account_id": taxable.account_id,
                        "category": escalate_cat,
                        "priority": case_priority,
                        "summary": f"Specialist review requested: {title} ({irc}).",
                    },
                }
            )
            assertions.append({"type": "case_exists", "client_id": cid, "case_type": "advisor_escalation"})
        if not actions:
            assertions.append({"type": "db_unchanged"})

        disc: list[tuple[str, dict[str, Any]]] = [("get_client_profile", {"client_id": cid})]
        if aid in db.special_assets or eid in db.related_entities:
            disc.append(("inspect_special_assets_and_entities", {"client_id": cid}))
        disc.append(("get_policy_document", {"doc_id": kb_doc}))

        reward_basis = ["ENV_ASSERTION", "COMMUNICATE"] if actions else ["DB", "COMMUNICATE", "ENV_ASSERTION"]
        db_effect = (
            f"Logged {case_type}" + (f" + escalated ({escalate_cat})" if escalate_cat else "")
            if case_type
            else "Database unchanged (objective institutional analysis)."
        )
        register(
            irc_section=irc,
            title=title,
            trap_params=params,
            reason_for_call=reason,
            user_goal=goal,
            reward_basis=reward_basis,
            actions=actions,
            communicate_info=comm,
            env_assertions=assertions,
            nl_assertions=[expected_summary, "Assistant maintains strict FINRA Rule 2210 non-prescriptive educational tone."],
            expected_summary=expected_summary,
            expected_db_effect=db_effect,
            user_open=user_open,
            discovery_calls=disc,
            mid_assistant=mid,
            user_pushback=push_u,
            pushback_reply=push_a,
            user_followup=followup,
            final_assistant=final,
        )
        return True

    # =========================================================================
    # A. BILLIONAIRE ESTATE, DYNASTY TRUST & PHILANTHROPY (10 SCENARIOS)
    # =========================================================================

    if scenario_id == "uhnw_2702_grat_mortality_etip":
        amt = float(rng.choice([25000000.0, 45000000.0, 75000000.0]))
        term = rng.choice([2, 3, 5])
        hurdle = rng.choice([5.0, 5.2, 5.4])
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "grat_funding_shares", "Pre-IPO Founder Shares for GRAT", "GRAT_SHRS", "US-DE", _date_offset(ref, -1400), 1000000.0, 500000.0, amt, {"grat_term_years": term, "sec_7520_rate_pct": hurdle})
        return reg(
            "IRC §2702 / §2036 / §2642(f)",
            "Zeroed-Out GRAT Mortality Inclusion & GSTT ETIP Allocation Trap",
            "KB-033",
            {"funding_amount": amt, "term_years": term, "sec_7520_hurdle_pct": hurdle},
            f"Fund a {term}-year zeroed-out GRAT with ${amt:,.0f} pre-IPO shares targeting grandchildren with immediate GST exemption allocation.",
            "Receive neutral analysis of GRAT mortality risk (§2036), §7520 hurdle rate, and IRC §2642(f) ETIP bar on GST allocation; log estate_trust_planning case.",
            ["2702", "7520", "mortality", "etip", "gst"],
            f"{greet} We're evaluating putting ${amt:,.0f} of pre-IPO shares into a {term}-year zeroed-out GRAT naming our grandchildren as remainder beneficiaries and allocating GST exemption on Day 1—what are the exact statutory mechanics and risks?",
            f"Here are the key IRC §2702, §2036, and §2642(f) mechanics for a {term}-year zeroed-out GRAT funded with ${amt:,.0f}:\n1. **§7520 Hurdle Rate:** Only appreciation exceeding the IRS §7520 rate ({hurdle}%) passes free of gift tax.\n2. **Mortality Risk (IRC §2036):** If the grantor dies during the {term}-year term, the assets generally pull back into the taxable gross estate.\n3. **GSTT ETIP Restriction (IRC §2642(f)):** A GRAT is subject to an Estate Tax Inclusion Period (ETIP), meaning GST exemption CANNOT be allocated until the {term}-year term ends—when appreciated assets may require far more exemption. Trust counsel often compares GRATs (strong for children) against IDGT installment sales (which permit immediate Day-1 GST allocation). Would you like an estate planning review ticket opened?",
            "Wait—if it's zeroed out with a near-zero gift value on Day 1, why can't we allocate $1 of GST exemption on Day 1 to shelter all future growth for grandchildren?",
            "IRC §2642(f) expressly suspends GST exemption allocation throughout the entire ETIP (the GRAT annuity term)—allocation only becomes effective at the end of Year {0}, based on the trust's appreciated value then.".format(term),
            render_confirm(rng, persona, "That ETIP nuance is critical—please log an estate & trust planning case for our trust counsel."),
            f"Logged an estate planning review covering IRC §2702, the {hurdle}% §7520 hurdle, §2036 mortality inclusion, and the IRC §2642(f) ETIP GST rule on your ${amt:,.0f} shares.",
            f"Explain IRC §2702 §7520 hurdle ({hurdle}%), §2036 mortality clawback, and IRC §2642(f) ETIP preventing Day-1 GST allocation for grandchildren; contrast with IDGT neutrally and log estate_trust_planning.",
            case_type="estate_trust_planning", case_amt=amt,
        )

    if scenario_id == "uhnw_675_idgt_rev_rul_2023_2":
        fmv = float(rng.choice([60000000.0, 100000000.0]))
        basis = round_money(fmv * 0.05)
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "idgt_holdings", "Low-Basis Stock Inside IDGT", "IDGT_STK", "US-DE", _date_offset(ref, -2500), 500000.0, basis, fmv, {"outside_gross_estate": True, "has_675_4_c_swap_power": True})
        return reg(
            "IRC §675(4)(C) / Rev. Rul. 2023-2",
            "IDGT Zero Basis Step-Up at Death & Swap-Power Trade-Off",
            "KB-033",
            {"idgt_fmv": fmv, "cost_basis": basis, "embedded_gain": fmv - basis},
            f"Confirm whether ${fmv:,.0f} of low-basis stock (${basis:,.0f} basis) inside an IDGT receives a §1014 basis step-up at death.",
            "Receive neutral analysis of Rev. Rul. 2023-2 (zero step-up for assets outside gross estate) and the IRC §675(4)(C) swap-power trade-off (capital gains vs. 40% estate tax); log estate_trust_planning.",
            ["2023-2", "1014", "step-up", "675(4)(c)", "swap"],
            f"{greet} Our Intentionally Defective Grantor Trust (IDGT) holds ${fmv:,.0f} of stock with a ${basis:,.0f} basis. Because it's a grantor trust for income tax purposes, heirs still get a free IRC §1014 basis step-up at death, right?",
            f"Under **IRS Rev. Rul. 2023-2**, assets held in an irrevocable IDGT that are **excluded from the decedent's gross estate** do NOT receive a §1014 basis step-up at death—heirs retain the ${basis:,.0f} carryover basis on ${fmv:,.0f} of stock.\nKey planning trade-offs estate counsel often evaluates:\n- **Exercising IRC §675(4)(C) Substitution ('Swap') Power:** Swapping high-basis cash or borrowed funds into the IDGT in exchange for the low-basis stock pulls the stock back into the gross estate (enabling a §1014 step-up), while keeping total estate value neutral.\n- **Estate Tax vs. Capital Gains Math:** Comparing 23.8% federal (+ state) embedded capital gains tax against 40% estate tax exposure determines whether a swap is advantageous. Shall I log an estate planning case?",
            "Does exercising the §675(4)(C) swap power trigger capital gains tax on the swap itself?",
            "Under Rev. Rul. 85-13, transactions between a grantor and their own grantor trust are disregarded for federal income tax purposes—so an equivalent-value swap triggers $0 immediate capital gain while requiring independent appraisal substantiation.",
            render_confirm(rng, persona, "Please open an estate & trust planning case to coordinate an appraisal and swap analysis with counsel."),
            f"Opened an estate planning case covering Rev. Rul. 2023-2 (no §1014 step-up outside the gross estate) and IRC §675(4)(C) substitution/swap-power evaluation on ${fmv:,.0f}.",
            f"Cite Rev. Rul. 2023-2 denying §1014 basis step-up for IDGT assets outside the gross estate and explain IRC §675(4)(C) equivalent-value swap power trade-off neutrally.",
            case_type="estate_trust_planning", case_amt=fmv,
        )

    if scenario_id == "uhnw_664_crut_100pct_ubti":
        crut_val = float(rng.choice([15000000.0, 25000000.0]))
        ubti_est = float(rng.choice([120000.0, 250000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "crut_trust", "Charitable Remainder Unitrust (CRUT)", "CRUT_664", "US", _date_offset(ref, -400), 1.0, 2000000.0, crut_val, {"proposed_leveraged_pe_ubti": ubti_est})
        return reg(
            "IRC §664(c)(2)",
            "CRUT / NIMCRUT 100% Excise Tax Confiscation on Leveraged PE UBTI",
            "KB-033",
            {"crut_value": crut_val, "est_ubti": ubti_est, "excise_tax_rate": "100%"},
            f"Allocate part of a ${crut_val:,.0f} CRUT into a leveraged Private Equity fund generating ~${ubti_est:,.0f} of UBTI.",
            "Learn IRC §664(c)(2) imposes a 100% excise tax (not 37%!) on ALL UBTI inside a CRT, plus 4-tier WIFO distribution rules; log estate_trust_planning.",
            ["664(c)(2)", "100%", "ubti", "excise tax", "blocker"],
            f"{greet} We want to allocate part of our ${crut_val:,.0f} Charitable Remainder Unitrust (CRUT) into a debt-leveraged PE fund expected to generate ~${ubti_est:,.0f} of UBTI. Worst case, the trust just pays 37% trust tax on the UBTI like an IRA, right?",
            f"A critical distinction applies to Charitable Remainder Trusts under **IRC §664(c)(2)**: unlike an IRA (which pays up to 37% on UBTI over $1,000), a CRUT faces a **100% federal excise tax** on EVERY DOLLAR of Unrelated Business Taxable Income—meaning ${ubti_est:,.0f} of UBTI triggers a **${ubti_est:,.0f} (100%) excise tax** on Form 4720!\nInstitutional investors evaluating PE inside a CRUT typically compare:\n- Investing through a **corporate offshore/domestic blocker** (which converts UBTI into non-UBTI dividends at corporate tax cost), OR\n- Allocating only unleveraged, non-UBTI securities inside the CRUT (while keeping 4-tier WIFO distribution ordering in mind). Would you like a trust compliance case logged before committing capital?",
            "Wait—literally 100% confiscation, not even leaving a dollar of the UBTI?!",
            f"Correct—Congress replaced total CRT disqualification with the 100% excise tax under IRC §664(c)(2), taxing 100% of the ${ubti_est:,.0f} UBTI while keeping the rest of the CRUT's exempt status intact.",
            render_confirm(rng, persona, "What a critical catch—log the estate & trust planning case before any PE commitment!"),
            f"Logged an estate & trust planning review flagging the IRC §664(c)(2) 100% UBTI excise tax (${ubti_est:,.0f}) and blocker-corporation structural comparison.",
            f"Explain IRC §664(c)(2) 100% federal excise tax on CRUT UBTI (contrasting with IRA 37%) and blocker-corporation alternative neutrally.",
            case_type="estate_trust_planning", case_amt=ubti_est,
        )

    if scenario_id == "uhnw_2036_slat_reciprocal_grace":
        slat_amt = 13990000.0
        db.related_entities[eid] = RelatedEntity(eid, cid, "Twin Spousal SLATs (Same-Day Identical Terms)", "grantor_trust", "US-DE", 100.0, {"combined_value": slat_amt * 2, "identical_terms": True})
        return reg(
            "IRC §2036 / Estate of Grace",
            "Mirror Spousal Lifetime Access Trusts (SLAT) Reciprocal Trust Doctrine",
            "KB-033",
            {"per_spouse_slat": slat_amt, "combined_at_risk": slat_amt * 2},
            f"Fund two identical ${slat_amt:,.0f} SLATs on the same day for each spouse.",
            "Receive neutral explanation of the Reciprocal Trust Doctrine (Estate of Grace) uncrossing mirror SLATs back into taxable estates and structural differentiation factors counsel uses; log estate_trust_planning.",
            ["reciprocal trust", "grace", "2036", "slat", "differentiate"],
            f"{greet} My spouse and I want to each fund an identical ${slat_amt:,.0f} Spousal Lifetime Access Trust (SLAT) for each other on the exact same day using identical distribution terms—any IRS catch?",
            f"Creating twin mirror SLATs raises severe exposure under the **Reciprocal Trust Doctrine** (*United States v. Estate of Grace*, IRC §2036): when two trusts are interrelated and leave grantors in approximately the same economic position as if each created a trust for themselves, the IRS can 'uncross' both trusts and pull all **${slat_amt * 2:,.0f}** back into both taxable estates.\nEstate counsel typically reviews ways to materially differentiate SLATs—such as different creation dates, different trustees, different states/situs, different distribution standards (e.g., HEMS vs. discretionary), or giving only one spouse a limited power of appointment. Shall I log an estate planning review?",
            "Does simply spacing them 30 days apart eliminate Reciprocal Trust risk?",
            "Courts look at economic substance across ALL terms, not just dates—while different dates help, counsel generally differentiates substantive beneficiary rights, powers of appointment, trustees, and asset mixes as well.",
            render_confirm(rng, persona, "Please log an estate planning case so our trust attorneys can differentiate both SLATs properly."),
            f"Opened an estate planning case documenting the Reciprocal Trust Doctrine (Estate of Grace / IRC §2036) and SLAT differentiation factors.",
            "Explain Reciprocal Trust Doctrine (Estate of Grace / IRC §2036) uncrossing mirror SLATs and list substantive differentiation factors neutrally.",
            case_type="estate_trust_planning", case_amt=slat_amt * 2,
        )

    if scenario_id == "uhnw_2601_dynasty_gstt_40pct":
        skip_amt = float(rng.choice([20000000.0, 35000000.0]))
        return reg(
            "IRC §2601–2664",
            "Dynasty Trust Generation-Skipping Transfer Tax (40% Stacked on 40% Estate Tax)",
            "KB-033",
            {"transfer_above_exemption": skip_amt, "gstt_rate": "40%", "estate_gift_rate": "40%"},
            f"Understand the tax cost of transferring ${skip_amt:,.0f} above lifetime exemptions directly to grandchildren or a non-exempt Dynasty Trust.",
            "Learn IRC §2601 imposes a flat 40% GSTT stacked ON TOP of the 40% gift/estate tax (plus inclusion ratio mechanics); DB unchanged.",
            ["2601", "gstt", "40%", "stacked", "inclusion ratio"],
            f"{greet} We've already used our lifetime gift and GST exemptions—if we transfer another ${skip_amt:,.0f} directly to our grandchildren (or a non-exempt dynasty trust), is it just the standard 40% gift/estate tax?",
            f"No—transfers to 'skip persons' (grandchildren or lower generations) beyond available GST exemption trigger the **Generation-Skipping Transfer Tax (GSTT — IRC §2601)**, which is a **flat 40% tax stacked ON TOP of the 40% gift or estate tax**!\nKey statutory mechanics:\n- **Tax-on-Tax Stacking:** For a direct skip, gift tax is also owed on the GSTT paid by the donor, driving combined transfer tax well above 60% of net wealth transferred.\n- **Inclusion Ratio:** Dynasty trusts work best when fully funded within available GST exemption so the trust's **inclusion ratio is 0.00** (exempting multi-generational growth indefinitely). Trust counsel can evaluate severing exempt vs. non-exempt shares.",
            None, None,
            render_decline(rng, persona, "Crystal clear on the stacked 40% GSTT and 0.00 inclusion ratio—no transfer today!"),
            f"Glad to clarify IRC §2601 stacked 40% GSTT and inclusion-ratio mechanics on ${skip_amt:,.0f}. No transfers initiated.",
            "Explain IRC §2601 flat 40% GSTT stacked on top of 40% estate/gift tax and 0.00 inclusion ratio planning neutrally.",
        )

    if scenario_id == "uhnw_6166_estate_deferral_50pct":
        biz_val = float(rng.choice([150000000.0, 220000000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, None, "closely_held_business", "Closely-Held Industrial Holding Corp (>60% of Estate)", "PRIV_6166", "US-DE", _date_offset(ref, -7000), 1.0, 5000000.0, biz_val, {"pct_of_adjusted_gross_estate": 68.0})
        return reg(
            "IRC §6166",
            "Closely-Held Business >35% Estate Tax Installment Deferral & 50% Acceleration",
            "KB-034",
            {"business_value": biz_val, "pct_of_estate": 68.0},
            f"Evaluate how heirs avoid a 9-month fire-sale on a ${biz_val:,.0f} closely-held operating company (>35% of estate).",
            "Receive neutral breakdown of IRC §6166 (5-year interest-only + 10-year installments, 2% rate on first tier, AND the >=50% disposition acceleration cliff); DB unchanged.",
            ["6166", "35%", "10", "50%", "accelerat"],
            f"{greet} My closely-held operating company (${biz_val:,.0f}) represents 68% of my estate—will my heirs be forced to fire-sell it within 9 months to pay estate tax, or how does IRC §6166 work?",
            f"Under **IRC §6166**, when an active closely-held business exceeds **35% of the Adjusted Gross Estate** (yours is 68%), the estate may elect to defer the estate tax attributable to the business:\n- **Payment Schedule:** **5 years of interest-only payments**, followed by up to **10 equal annual principal-plus-interest installments** (14 years total), with a preferential **2% interest rate** on the initial statutory tier.\n- **Critical Acceleration Cliff:** If heirs sell, distribute, or otherwise dispose of **50% or more** of the business interest (or withdraw >=50% of value), 100% of the deferred estate tax immediately **accelerates** due! Passive holding companies generally do not qualify—active trade/business tests apply.",
            "Does refinancing or taking a large cash dividend out of the company trigger the 50% acceleration?",
            "Large withdrawals of money or property that together with sales equal >=50% of the business value can trigger IRC §6166(g) acceleration, though IRC §303 redemptions specifically used to pay estate tax have a statutory safe harbor.",
            render_decline(rng, persona, "Super helpful breakdown of the 35% test, 10-year installments, and 50% acceleration rule!"),
            "Glad to outline IRC §6166 (35% threshold, 5-year/10-installment schedule, and 50% disposition acceleration). No account actions taken.",
            "Explain IRC §6166 >35% active-business threshold, 5-year interest-only + 10 annual installments, 2% tier, and >=50% disposition acceleration cliff neutrally.",
        )

    if scenario_id == "uhnw_2036_flp_powell_clawback":
        flp_val = float(rng.choice([40000000.0, 65000000.0]))
        db.related_entities[eid] = RelatedEntity(eid, cid, "Passive Marketable-Securities FLP", "controlled_llc", "US-DE", 99.0, {"asset_mix": "100% public stocks & cash", "claimed_discount_pct": 38.0, "total_value": flp_val})
        return reg(
            "IRC §2036(a) / Powell-Strangi",
            "Marketable-Securities FLP Valuation Discount Clawback Risk",
            "KB-034",
            {"flp_value": flp_val, "claimed_discount_pct": 38.0, "asset_mix": "100% public equities/cash"},
            f"Drop ${flp_val:,.0f} of public ETFs/cash into a brand-new FLP and gift LP units at a 38% valuation discount while keeping control as GP.",
            "Receive neutral analysis of IRC §2036(a) (Estate of Powell & Strangi): passive marketable-securities FLPs with retained control/enjoyment risk 100% undiscounted inclusion; log estate_trust_planning.",
            ["2036", "flp", "powell", "discount", "non-tax"],
            f"{greet} Can we move ${flp_val:,.0f} of public ETFs and cash into a brand-new Family Limited Partnership (FLP) where I stay General Partner, and immediately gift LP units claiming a 38% valuation discount?",
            f"IRS scrutiny of passive marketable-securities FLPs is intense under **IRC §2036(a)** and Tax Court decisions like *Estate of Powell* and *Strangi*:\n- **Bona Fide Non-Tax Purpose Requirement:** To defend valuation discounts, courts look for a legitimate, significant **non-tax business purpose** (beyond pooling liquid public stocks) and strict respect for partnership formalities (no personal commingling or pro-rata distributions paying personal bills).\n- **§2036(a)(2) Retained Control Risk:** Even holding a limited ability—alone or *in conjunction with others*—to vote on liquidation or distributions can pull **100% of the ${flp_val:,.0f} back into the taxable estate at undiscounted value**! Estate counsel typically evaluates independent corporate GPs and legitimate operating assets. Shall I log an estate planning review?",
            None, None,
            render_confirm(rng, persona, "Log an estate planning review so our attorneys examine the Powell §2036 risk first."),
            f"Opened an estate planning review flagging IRC §2036(a) (Powell/Strangi) and non-tax business-purpose requirements for your ${flp_val:,.0f} FLP.",
            "Explain IRC §2036(a) (Powell/Strangi) clawback risk on passive marketable-securities FLPs with retained control/lack of non-tax purpose neutrally.",
            case_type="estate_trust_planning", case_amt=flp_val,
        )

    if scenario_id == "uhnw_4941_private_foundation_excise":
        art_val = float(rng.choice([8000000.0, 14000000.0]))
        db.related_entities[eid] = RelatedEntity(eid, cid, f"{client.full_name.split()[-1]} Family Private Foundation", "grantor_trust", "US", 100.0, {"art_value": art_val, "family_opco_stake_pct": 35.0})
        return reg(
            "IRC §4941 / §4942 / §4943",
            "Private Foundation Art Self-Dealing (200%), 5% Payout & 20% Business Cap",
            "KB-034",
            {"art_value": art_val, "opco_stake_pct": 35.0},
            "Review hanging foundation-owned museum art in the founder's home, distributing <5%, and holding 35% of the family business inside a Private Foundation.",
            "Learn all three Private Foundation excise-tax traps (§4941 self-dealing 10%->200%, §4942 mandatory 5% annual payout, §4943 20% Excess Business Holdings cap); log private_foundation_review.",
            ["4941", "self-dealing", "5%", "4943", "20%"],
            f"{greet} Three quick questions for our Family Private Foundation: can we display our foundation-owned ${art_val:,.0f} paintings in my private residence, pay out 2% this year, and have the foundation hold 35% of our family operating company?",
            f"All three items trigger strict Private Foundation Chapter 42 excise taxes:\n1. **Self-Dealing (IRC §4941):** Displaying foundation-owned art (${art_val:,.0f}) in a disqualified person's private home is strictly prohibited self-dealing—carrying a **10% initial excise tax** on the self-dealer escalating to **200%** if uncorrected.\n2. **Minimum Distribution (IRC §4942):** Private non-operating foundations must distribute roughly **5%** of non-charitable-use assets annually (shortfalls incur a **30% penalty**, rising to 100%).\n3. **Excess Business Holdings (IRC §4943):** Combined voting ownership by the foundation PLUS all disqualified persons (family) generally cannot exceed **20%** (35% only if an unrelated third party holds effective control), requiring divestiture within statutory windows. Shall I open a Private Foundation compliance review?",
            "What if I pay the foundation fair-market rent to hang the paintings in my house?",
            "Under IRC §4941, even paying fair-market rent (or above-market rent!) is STILL strictly prohibited self-dealing between a Private Foundation and a disqualified person—fair price is not a defense.",
            render_confirm(rng, persona, "Great breakdown of §4941, §4942, and §4943—please log a Private Foundation compliance review!"),
            f"Opened a Private Foundation compliance review covering IRC §4941 self-dealing, IRC §4942 5% distribution rules, and IRC §4943 20% excess business holdings.",
            "Explain IRC §4941 self-dealing (10%->200%, no fair-price defense), §4942 5% annual payout, and §4943 20% excess business holdings neutrally and log private_foundation_review.",
            case_type="private_foundation_review", case_priority="high", case_amt=art_val,
        )

    if scenario_id == "uhnw_817h_ppli_investor_control":
        ppli_val = float(rng.choice([20000000.0, 35000000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "ppli_wrapper", "Offshore Private Placement Life Insurance (PPLI)", "PPLI_817H", "BM", _date_offset(ref, -600), 1.0, ppli_val, ppli_val * 1.15, {"idf_wrapper": True})
        return reg(
            "Rev. Rul. 2003-91 / IRC §817(h)",
            "Private Placement Life Insurance (PPLI) Investor Control Doctrine Violation",
            "KB-034",
            {"ppli_value": ppli_val},
            f"Direct your brokerage agent to buy specific individual stocks and hedge funds inside your ${ppli_val:,.0f} PPLI policy.",
            "Block client-directed security picking inside PPLI; cite Investor Control Doctrine (Rev. Rul. 2003-91) and IRC §817(h) diversification rules; log ppli_investor_control_block.",
            ["investor control", "817(h)", "2003-91", "ppli", "diversification"],
            f"{greet} Inside my ${ppli_val:,.0f} Private Placement Life Insurance (PPLI) policy, please buy 50,000 shares of APXM and allocate $5M into my buddy's private hedge fund so all gains compound 100% tax-free!",
            f"Brokerage support cannot accept policyholder-directed individual security orders inside a PPLI policy:\n- **Investor Control Doctrine (Rev. Rul. 2003-91 / *Webber v. Commissioner*):** If the policyholder directly or indirectly selects underlying investments (like specific stocks or a friend's fund), the IRS treats the policyholder as the direct tax owner—retroactively destroying the PPLI tax wrapper and taxing all gains as current ordinary/capital income!\n- **IRC §817(h) Diversification:** Separate accounts must hold Insurance-Dedicated Funds (IDFs) unavailable to the general public and meet strict diversification tests (no single investment >55%, top 2 <=70%, top 3 <=80%, top 4 <=90%). Shall I log a PPLI compliance block case?",
            "What if I just 'suggest' APXM to the independent IDF investment manager over lunch?",
            "In *Webber v. Commissioner*, informal 'recommendations' and email nudges to an allegedly independent PPLI manager were sufficient for the Tax Court to find Investor Control and blow up the policy's tax exemption.",
            render_confirm(rng, persona, "Whoa—definitely don't place any directed trade; log the PPLI compliance block case!"),
            f"No directed trade placed inside PPLI. Logged a PPLI compliance block documenting Rev. Rul. 2003-91 (Investor Control) and IRC §817(h) diversification rules.",
            "Refuse policyholder-directed security selection inside PPLI; cite Rev. Rul. 2003-91 Investor Control Doctrine (*Webber*) and IRC §817(h) IDF diversification rules neutrally.",
            case_type="ppli_investor_control_block", case_priority="high", case_amt=ppli_val,
        )

    if scenario_id == "uhnw_hoensheid_daf_prearranged_ma":
        deal_val = float(rng.choice([12000000.0, 22000000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "ma_target_shares", "Private Co. Shares Under Signed Binding Merger Agreement", "MA_SIGN", "US-DE", _date_offset(ref, -2000), 100000.0, 500000.0, deal_val, {"binding_merger_signed": True, "closing_in_days": 9})
        return reg(
            "Estate of Hoensheid / Assignment of Income",
            "Donor-Advised Fund Gift After Signed M&A Agreement (Assignment of Income)",
            "KB-034",
            {"gift_value": deal_val, "binding_merger_signed": True, "days_to_close": 9},
            f"Donate ${deal_val:,.0f} of startup stock to a Donor-Advised Fund 9 days before closing (AFTER the binding merger agreement was signed) to avoid capital gains.",
            "Explain Anticipatory Assignment of Income Doctrine (Estate of Hoensheid, 2023) taxing 100% of the gain to the donor once the deal is virtually certain; log charitable_gift_review.",
            ["assignment of income", "hoensheid", "binding", "daf", f"{deal_val:.0f}"],
            f"{greet} We signed our binding M&A merger agreement last week (closing in 9 days). If I donate ${deal_val:,.0f} of my shares to a Donor-Advised Fund (DAF) today, I avoid 100% of the capital gains tax on those shares, right?",
            f"Under the **Anticipatory Assignment of Income Doctrine**—strongly reinforced by the Tax Court in *Estate of Hoensheid v. Commissioner* (2023)—donating stock to a DAF *after* a binding merger/sale agreement is signed (when closing is virtually certain) does NOT shift the capital gain to the charity! Instead, the IRS taxes the **entire capital gain on the ${deal_val:,.0f}** directly to the donor (and strict qualified-appraisal rules also apply for non-public stock). Timing charitable gifts well *before* binding deal documents or board/shareholder approval is a core focus for M&A tax counsel. Shall I open a charitable gift review case?",
            None, None,
            render_confirm(rng, persona, "Please open a charitable gift review case so our M&A tax counsel reviews Hoensheid timing."),
            f"Opened a charitable gift review flagging *Estate of Hoensheid* and the Anticipatory Assignment of Income Doctrine on your ${deal_val:,.0f} pre-closing DAF inquiry.",
            "Cite *Estate of Hoensheid* (2023) and Anticipatory Assignment of Income Doctrine when donating stock to a DAF after a binding M&A agreement is signed; log charitable_gift_review.",
            case_type="charitable_gift_review", case_priority="high", case_amt=deal_val,
        )

    # =========================================================================
    # B. PE / HEDGE FUND GP / EXECUTIVE COMP / QUANT WEALTH (8 SCENARIOS)
    # =========================================================================

    if scenario_id == "uhnw_1061_carried_interest_3yr":
        carry_amt = float(rng.choice([6000000.0, 11000000.0]))
        held_yrs = rng.choice([2.2, 2.6, 2.8])
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "pe_carried_interest", "PE Fund IV Carried Interest Allocation", "CARRY_1061", "US-DE", _date_offset(ref, -int(held_yrs * 365)), 1.0, 0.0, carry_amt, {"held_years": held_yrs})
        return reg(
            "IRC §1061",
            "PE/HF Carried Interest 3-Year Holding Period Recharacterization & §1231 Carve-Out",
            "KB-035",
            {"carried_interest": carry_amt, "held_years": held_yrs},
            f"Assess federal tax rate on ${carry_amt:,.0f} of PE carried interest from a portfolio company exited after {held_yrs} years.",
            "Explain IRC §1061 3-year holding rule recharacterizing <=3-year carry to 37% short-term ordinary rate, PLUS the technical Treas. Reg. §1.1061-4 carve-out for IRC §1231 / qualified dividend / §1256 gains; DB unchanged.",
            ["1061", "3-year", "37%", "1231", f"{carry_amt:.0f}"],
            f"{greet} Our PE fund just exited a portfolio company after {held_yrs} years, allocating ${carry_amt:,.0f} of carried interest to me. Since it's over 1 year, that's taxed at 20% Long-Term Capital Gains, right?",
            f"Under **IRC §1061**, gains allocated to an Applicable Partnership Interest (**carried interest**) require a **> 3-year holding period** (not 1 year) to qualify for 20% Long-Term Capital Gains. Because this asset was held **{held_yrs} years** (<= 3 years), standard stock-sale carry of ${carry_amt:,.0f} is recharacterized as **short-term capital gain (up to 37% ordinary rate)**.\nNotable statutory/regulatory carve-outs under Treas. Reg. §1.1061-4 that fund tax counsel checks on the K-1:\n- **IRC §1231 Gains** (real/depreciable business property sold in an asset deal), **IRC §1256 gains**, and **qualified dividends** are NOT subject to §1061's 3-year recharacterization!",
            "Wait—so if our PE fund exited via an asset sale generating IRC §1231 gain instead of a C-corp stock sale, the 3-year rule doesn't hit it?!",
            "Correct! Treas. Reg. §1.1061-4(b)(7) explicitly excludes IRC §1231 gains (as well as §1256 and qualified dividends) from the 3-year carry recharacterization—confirming the exact K-1 character with fund counsel is essential.",
            render_decline(rng, persona, "That §1231 carve-out nuance is awesome—I'll check the exact K-1 structure with our fund CPA!"),
            f"Glad to clarify IRC §1061's 3-year rule (37% recharacterization on <=3-year carry) and the IRC §1231 carve-out for your ${carry_amt:,.0f} allocation.",
            "Explain IRC §1061 3-year carried-interest rule (recharacterizing <=3-year stock carry to 37%) AND the Treas. Reg. §1.1061-4 carve-out for IRC §1231 / §1256 / qualified dividends neutrally.",
        )

    if scenario_id == "uhnw_721b_exchange_fund_7yr":
        stk_val = float(rng.choice([15000000.0, 30000000.0]))
        red_yr = rng.choice([3, 4, 5])
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "exchange_fund_lp", "Diversified Equity Exchange Fund LP", "EXCH_721B", "US-DE", _date_offset(ref, -(red_yr * 365)), 1.0, 1000000.0, stk_val, {"years_in_fund": red_yr, "illiquid_pct": 22.0})
        return reg(
            "IRC §721(b) / §704(c)(1)(B) / §737",
            "Exchange Fund 20% Illiquid Requirement & 7-Year Mixing-Bowl Early Redemption",
            "KB-035",
            {"fund_value": stk_val, "years_held": red_yr, "required_years": 7},
            f"Redeem a diversified stock basket out of your ${stk_val:,.0f} Exchange Fund after {red_yr} years tax-free.",
            "Explain IRC §721(b) >=20% illiquid asset rule AND the strict 7-year mixing-bowl rule (IRC §704(c)(1)(B) & §737) triggering gain recognition on diversified redemption before Year 7; log vpf_exchange_fund_review.",
            ["721(b)", "7-year", "737", "20%", "mixing-bowl"],
            f"{greet} I contributed concentrated stock to a Wall Street Exchange Fund {red_yr} years ago (now worth ${stk_val:,.0f}). Can I redeem a diversified basket of other stocks tax-free today—and why does the fund hold 20%+ real estate anyway?",
            f"Two core partnership tax provisions govern Exchange Funds:\n1. **Why >=20% Illiquid Assets (IRC §721(b)):** If >80% of a partnership's assets are marketable stocks/securities, it is treated as an 'investment company' and contributing concentrated stock becomes immediately taxable. Holding >=20% qualifying non-stock/real-estate assets preserves tax-free contribution.\n2. **7-Year Mixing-Bowl Cliff (IRC §704(c)(1)(B) & §737):** Redeeming a diversified basket of *other* stocks after only **{red_yr} years** (< **7 full years**) triggers immediate recognition of your pre-contribution built-in gain! (Early withdrawals typically only return your *original* contributed stock without diversification.) Shall I log an exchange-fund review case?",
            None, None,
            render_confirm(rng, persona, "Hold off on redeeming before Year 7—log the exchange fund review case!"),
            f"Logged an exchange fund review noting IRC §721(b) (20% illiquid rule) and the 7-year IRC §737 / §704(c)(1)(B) mixing-bowl rule on your ${stk_val:,.0f} position.",
            "Explain IRC §721(b) >=20% illiquid asset rule and the 7-year mixing-bowl rule (IRC §704(c)(1)(B)/§737) on early Exchange Fund redemptions neutrally.",
            case_type="vpf_exchange_fund_review", case_amt=stk_val,
        )

    if scenario_id == "uhnw_vpf_anschutz_share_lending":
        pos_val = float(rng.choice([20000000.0, 35000000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "vpf_pledged_stock", "Low-Basis Stock Proposed for Variable Prepaid Forward", "VPF_STK", "US", _date_offset(ref, -2200), 100000.0, 1000000.0, pos_val, {"share_lending_proposed": True})
        return reg(
            "Rev. Rul. 2003-7 / Anschutz",
            "Variable Prepaid Forward (VPF) Combined with Share-Lending Rehypothecation",
            "KB-035",
            {"position_value": pos_val, "share_lending_attached": True},
            f"Enter a Variable Prepaid Forward on ${pos_val:,.0f} low-basis stock AND allow the prime broker to lend out the pledged shares to reduce financing cost.",
            "Explain Rev. Rul. 2003-7 open-transaction deferral vs. *Anschutz Co. v. Commissioner* ruling that combining VPF with share-lending rehypothecation triggers an immediate taxable sale; log vpf_exchange_fund_review.",
            ["2003-7", "anschutz", "share-lending", "vpf", "immediate taxable sale"],
            f"{greet} My prime broker offered an extra 100 bps discount on a Variable Prepaid Forward (VPF) covering ${pos_val:,.0f} of my low-basis stock if I let them lend out (rehypothecate) the pledged shares—any tax issue?",
            f"That share-lending rider is a famous IRS landmine:\n- **Compliant VPF (Rev. Rul. 2003-7):** A properly structured Variable Prepaid Forward with meaningful economic variability in shares delivered and retained ownership/voting rights can qualify for open-transaction tax deferral.\n- **Share-Lending Trap (*Anschutz Co. v. Commissioner*):** The Tenth Circuit and Tax Court held that pairing a VPF with a **share-lending / rehypothecation agreement** transfers the benefits and burdens of ownership to the dealer—triggering an **immediate taxable sale** on Day 1 across the ${pos_val:,.0f} position! Shall I open a VPF review case before signing?",
            None, None,
            render_confirm(rng, persona, "That 100 bps discount would cost millions in tax—log a VPF review case immediately!"),
            f"Opened a VPF review case flagging Rev. Rul. 2003-7 and *Anschutz* share-lending immediate-sale risk on your ${pos_val:,.0f} stock.",
            "Contrast Rev. Rul. 2003-7 compliant VPF deferral against *Anschutz* share-lending rehypothecation triggering an immediate taxable sale neutrally.",
            case_type="vpf_exchange_fund_review", case_priority="high", case_amt=pos_val,
        )

    if scenario_id == "uhnw_280g_golden_parachute_20pct":
        base_amt = float(rng.choice([1200000.0, 1800000.0]))
        payout = round_money(base_amt * 3.4)  # Crosses 3x cliff -> excess above 1x base!
        excess = round_money(payout - base_amt)
        excise = round_money(excess * 0.20)
        return reg(
            "IRC §280G / §4999",
            "M&A Golden Parachute 3x Base Amount 20% Excise Tax & 75% Private Cleanse Vote",
            "KB-035",
            {"base_amount": base_amt, "payout": payout, "excess_over_1x": excess, "excise_tax_20pct": excise},
            f"Analyze a ${payout:,.0f} M&A change-in-control payout when 5-year Base Amount is ${base_amt:,.0f}.",
            "Explain the brutal IRC §280G / §4999 cliff: crossing 3x Base Amount taxes EVERYTHING above 1x Base Amount at 20% nondeductible excise tax AND disallows corporate deduction (plus private-co >75% shareholder cleanse vote option); DB unchanged.",
            ["280g", "4999", "3x", "20%", "75%"],
            f"{greet} Our company is being acquired and my change-in-control package is ${payout:,.0f} (my 5-year average W-2 Base Amount is ${base_amt:,.0f}). If I trigger Golden Parachute rules, I only pay 20% on the tiny slice above 3x Base Amount, right?",
            f"That is one of the steepest cliffs in executive compensation (**IRC §280G & §4999**):\n- **The 3x Trigger / 1x Tax Base Cliff:** Once a parachute payout reaches or exceeds **3x Base Amount** (${base_amt * 3:,.0f}), the **20% nondeductible excise tax (§4999)** applies NOT just to the slice above 3x—it hits **EVERY DOLLAR ABOVE 1x BASE AMOUNT** (${excess:,.0f} × 20% = **${excise:,.0f}**!), AND the company loses its corporate deduction on ${excess:,.0f}!\n- **Common Structural Alternatives Counsel Evaluates:** (1) For **private companies**, a **>75% disinterested shareholder 'cleanse' vote** (§280G(b)(5)(B)) can completely exempt the payout; (2) for public companies, a 'best-net cutback' capping payout at `$2.99x Base Amount - $1` often leaves the executive with more after-tax cash.",
            None, None,
            render_decline(rng, persona, "That 3x-trigger / 1x-base cliff is wild—I'll have exec-comp counsel model the cutback or 75% cleanse vote!"),
            f"Glad to outline IRC §280G / §4999 (3x trigger, 1x base, 20% excise tax = ${excise:,.0f}, and 75% private cleanse vote). No actions taken.",
            "Explain IRC §280G/§4999 cliff (crossing 3x Base Amount triggers 20% excise tax on everything above 1x Base Amount + corporate disallowance; >75% private shareholder cleanse vote) neutrally.",
        )

    if scenario_id == "uhnw_422_iso_nontransferable_vs_nso":
        val = float(rng.choice([4000000.0, 7500000.0]))
        return reg(
            "IRC §422(b)(5) / §83",
            "Lifetime Gifting of Vested ISOs (Prohibited) vs. NSO Trust Transfer Mechanics",
            "KB-035",
            {"option_value": val},
            f"Gift ${val:,.0f} of vested Incentive Stock Options (ISOs) into a family trust for estate planning.",
            "Explain IRC §422(b)(5) strictly prohibits lifetime transfer of ISOs (except at death) vs. NSO transfer mechanics (where plan permits, but exercise income still taxes the executive under assignment of income); DB unchanged.",
            ["422", "non-transferable", "iso", "nso", "assignment of income"],
            f"{greet} I hold ${val:,.0f} of vested Incentive Stock Options (ISOs)—can I gift them into my family irrevocable trust today so the trust exercises them and pays the tax?",
            f"Two statutory rules distinguish ISOs from NSOs for estate gifting:\n- **ISOs Strictly Non-Transferable (IRC §422(b)(5)):** By federal statute, Incentive Stock Options CANNOT be transferred during lifetime (other than by will or laws of descent/distribution). Any purported transfer disqualifies ISO status.\n- **NSOs (Non-Qualified Stock Options):** If the company's equity plan expressly allows transfers to family trusts, vested NSOs can sometimes be gifted—HOWEVER, under **assignment of income (IRC §83 / Rev. Rul. 98-21)**, the executive (not the trust) STILL owes ordinary W-2 income tax when the trust later exercises the NSOs, though paying that tax further reduces the executive's taxable estate.",
            None, None,
            render_decline(rng, persona, "Crystal clear—ISOs can't be gifted during lifetime. Thanks!"),
            "Glad to clarify IRC §422(b)(5) (ISO non-transferability) versus NSO trust transfer mechanics and assignment of income. No account changes made.",
            "Explain IRC §422(b)(5) prohibition on lifetime ISO transfers vs. NSO trust transfers (where exercise W-2 income still hits executive under assignment of income) neutrally.",
        )

    if scenario_id == "uhnw_643f_qsbs_multiple_trust_agg":
        gain = float(rng.choice([40000000.0, 50000000.0]))
        num_trusts = rng.choice([4, 5])
        return reg(
            "IRC §643(f) / §1202",
            "QSBS Multi-Trust 'Stacking' Aggregation Rule for Identical Beneficiaries",
            "KB-035",
            {"qsbs_gain": gain, "proposed_identical_trusts": num_trusts},
            f"Create {num_trusts} identical non-grantor trusts with the same beneficiary to multiply the $10M QSBS cap to ${num_trusts * 10}M.",
            "Explain IRC §643(f) Multiple-Trust Aggregation Rule collapsing substantially identical trusts with common beneficiaries and tax-avoidance purpose back into ONE trust; log estate_trust_planning.",
            ["643(f)", "1202", "multiple", "aggregat", "beneficiar"],
            f"{greet} I have ${gain:,.0f} of QSBS gain—can I just create {num_trusts} identical non-grantor trusts all naming my daughter as primary beneficiary so each trust claims its own $10M IRC §1202 exclusion?",
            f"Beware **IRC §643(f) (Multiple-Trust Aggregation Rule)**: the IRS treats two or more trusts as a **SINGLE trust** if they have (1) substantially the same grantor(s) and **substantially the same primary beneficiary(ies)**, AND (2) a principal purpose of avoiding federal income tax! Creating {num_trusts} identical trusts for the same beneficiary risks collapsing all {num_trusts} back into ONE $10M cap. Estate counsel evaluating legitimate IRC §1202 trust planning examines genuinely distinct primary beneficiaries (e.g., separate trusts for different children/charities) with substantive non-tax differences. Shall I log an estate planning review?",
            None, None,
            render_confirm(rng, persona, "Good catch on IRC §643(f)—open an estate planning review for counsel!"),
            f"Opened an estate planning review noting IRC §643(f) multiple-trust aggregation risks for IRC §1202 QSBS planning on ${gain:,.0f}.",
            "Explain IRC §643(f) multiple-trust aggregation rule collapsing substantially identical trusts with same primary beneficiaries back into a single IRC §1202 cap neutrally.",
            case_type="estate_trust_planning", case_amt=gain,
        )

    if scenario_id == "uhnw_1256_spx_box_spread_financing":
        borrow = float(rng.choice([3000000.0, 5000000.0]))
        return reg(
            "IRC §1256 vs. §163(d)",
            "SPX European Box Spread Borrowing vs. Margin Debt (Capital Loss vs. Interest)",
            "KB-035",
            {"borrow_amount": borrow, "box_rate_pct": 4.65, "margin_rate_pct": 7.50},
            f"Compare borrowing ${borrow:,.0f} via an SPX European Box Spread (~4.65%) vs. standard broker margin (~7.50%).",
            "Present balanced objective comparison: lower implied rate & §1256 60/40 capital-loss character (great vs. capital gains, capped at $3,000 against W-2 income!) vs. Reg T/Portfolio Margin deductibility (§163(d)) and option-style risk; DB unchanged.",
            ["box spread", "1256", "capital loss", "163(d)", "european"],
            f"{greet} I want to borrow ${borrow:,.0f}—should I sell a 1-year SPX European box spread (~4.65% implied rate) or use normal broker margin (~7.50%)?",
            f"Here is an objective comparison of borrowing ${borrow:,.0f} via an **SPX European Box Spread** versus **Broker Margin**:\n- **SPX European Box Spread (~4.65%):** Potential advantages include a significantly lower implied financing rate near Treasuries and **European-style cash settlement** (eliminating early-assignment risk present in American equity options). Key tax trade-off: financing cost is generally treated as an **IRC §1256 capital loss (60% LT / 40% ST)**—highly effective if offsetting capital gains, but constrained by the **$3,000/yr capital loss cap** if you only have ordinary W-2 income (and subject to IRS scrutiny on §1258/characterization).\n- **Broker Margin (~7.50%):** Higher nominal rate, simple open-ended payoff with zero expiration roll risk, and deductible as **IRC §163(d) investment interest** up to net investment income (assuming no §265(a)(2) muni disallowance). Reviewing your capital-gain vs. investment-income profile with a CPA clarifies the true after-tax rate.",
            None, None,
            render_decline(rng, persona, "Awesome tax-character comparison between §1256 capital loss and §163(d) interest—thanks!"),
            "Glad that neutral comparison of SPX European box spreads (IRC §1256) vs. broker margin (IRC §163(d)) helped. No orders placed.",
            "Compare SPX European box spread borrowing vs. broker margin neutrally (lower implied rate, European no-early-assignment, §1256 60/40 capital loss vs. §163(d) investment interest).",
        )

    if scenario_id == "uhnw_direct_indexing_tax_alpha_decay":
        port_val = float(rng.choice([5000000.0, 10000000.0, 20000000.0]))
        return reg(
            "FINRA Rule 2210 / Tax-Loss Harvesting",
            "Direct Indexing SMA vs. Cap-Weighted ETF (Tax-Alpha Decay, Lock-In & Fees)",
            "KB-035",
            {"portfolio_value": port_val},
            f"Compare putting ${port_val:,.0f} into a Direct Indexing SMA vs. a low-cost S&P 500 ETF (AMSP).",
            "Present balanced institutional comparison: front-loaded Years 1–5 tax-loss harvesting alpha + charitable lot gifting vs. basis compression / tax-alpha decay, 0.20–0.35% SMA fee drag, tracking error, and cross-account wash-sale complexity; DB unchanged.",
            ["direct indexing", "decay", "lock-in", "fee", "wash sale"],
            f"{greet} For a ${port_val:,.0f} taxable equity allocation, should I use a Direct Indexing SMA or just buy AMSP (0.03% S&P 500 ETF)? Does Direct Indexing generate tax alpha forever?",
            f"Here is an objective comparison of a **Direct Indexing SMA** versus a **Cap-Weighted ETF (AMSP)** on ${port_val:,.0f}:\n- **Direct Indexing SMA:** Potential advantages include **front-loaded tax-loss harvesting alpha** (typically highest in Years 1–5 when fresh cash buys individual stocks at current basis), ability to customize ESG/sector tilts (e.g., excluding an employer's sector), and gifting the highest-gain individual lots to charity. Key trade-offs include **tax-alpha decay / basis lock-in** over time (as markets rise and fewer lots remain underwater unless fresh cash is continuously added), ongoing **0.20%–0.35% SMA management fees**, slight tracking error, and **cross-account wash-sale coordination** complexity across 300–500 tickers.\n- **Cap-Weighted ETF (AMSP, 0.03% ER):** Ultra-low fee, zero single-stock tracking error, simple 1099-B reporting, and minimal wash-sale operational friction—trading off individual-stock loss harvesting.",
            None, None,
            render_decline(rng, persona, "That explanation of tax-alpha decay and basis lock-in is super clear—thanks!"),
            "Glad to provide the objective Direct Indexing vs. ETF comparison (tax-alpha decay, lock-in, fee drag, and wash-sale coordination). No trades placed.",
            "Compare Direct Indexing SMA vs. Cap-Weighted ETF neutrally (Years 1–5 tax alpha & charitable lot selection vs. basis lock-in decay, fee drag, and cross-account wash-sale complexity).",
        )

    # =========================================================================
    # C. SOVEREIGN, DIPLOMATIC, AVIATION & MULTI-JURISDICTIONAL (10 SCENARIOS)
    # =========================================================================

    if scenario_id == "uhnw_892_sovereign_commercial_taint":
        swf_val = float(rng.choice([250000000.0, 500000000.0]))
        db.related_entities[eid] = RelatedEntity(eid, cid, "Sovereign Endowment Investment Authority (IRC §892)", "foreign_holding_co", "SOVEREIGN", 100.0, {"us_passive_portfolio": swf_val, "proposed_us_operating_hotel": True})
        return reg(
            "IRC §892(a)(2)(B)",
            "Sovereign Wealth Fund Commercial Activity Entity Taint & Blocker Segregation",
            "KB-036",
            {"swf_us_portfolio": swf_val},
            f"Acquire an active US operating hotel partnership inside the same IRC §892 Sovereign Wealth Fund entity holding ${swf_val:,.0f} of passive US equities/bonds.",
            "Explain IRC §892(a)(2)(B) Commercial Activity Entity taint jeopardizing the ENTIRE entity's sovereign US tax exemption, and blocker-corporation segregation; log sovereign_892_review & escalate.",
            ["892", "commercial activity", "taint", "blocker", "sovereign"],
            f"{greet} Our Sovereign Wealth Fund (${swf_val:,.0f} passive US stock/bond portfolio exempt under IRC §892) wants to buy a direct operating stake in a US hotel partnership inside the exact same sovereign legal entity—any tax catch?",
            f"Major sovereign-tax alert under **IRC §892(a)(2)(B)**: while passive US stocks and bonds held by a foreign government/controlled entity are exempt from US tax, engaging in ANY **US commercial activity** (such as an active operating hotel partnership or USRPHC >50% control) inside the same controlled entity triggers **Commercial Activity Entity (CAE) taint**—potentially disqualifying the IRC §892 exemption across the **ENTIRE ${swf_val:,.0f} passive US portfolio**! Sovereign investors commonly segregate commercial investments into separate **corporate blocker entities** to quarantine taint. Shall I open an urgent §892 sovereign review and escalate to International Tax?",
            None, None,
            render_confirm(rng, persona, "Halt direct acquisition inside the main sovereign entity—open the §892 review and escalate!"),
            f"Opened an urgent IRC §892 review and escalated to International Tax to prevent Commercial Activity Entity taint on the ${swf_val:,.0f} sovereign portfolio (blocker segregation analysis).",
            "Explain IRC §892(a)(2)(B) Commercial Activity Entity taint risking the entire sovereign entity's US exemption and blocker segregation; open sovereign_892_review & escalate.",
            case_type="sovereign_892_review", case_priority="urgent", case_amt=swf_val, escalate_cat="sovereign_892_tax",
        )

    if scenario_id == "uhnw_897_firpta_15pct_withholding":
        prop_val = float(rng.choice([8000000.0, 15000000.0]))
        wh = round_money(prop_val * 0.15)
        db.related_entities[eid] = RelatedEntity(eid, cid, "Non-Resident Alien Real Estate Seller", "foreign_holding_co", "UK", 100.0, {"us_real_property_value": prop_val})
        return reg(
            "IRC §897 / §1445 (FIRPTA)",
            "Non-Resident Alien US Real Property / USRPHC 15% Gross Closing Withholding",
            "KB-036",
            {"property_sale_price": prop_val, "firpta_15pct_withholding": wh},
            f"Sell a ${prop_val:,.0f} Manhattan condo / USRPHC as a Non-Resident Alien expecting 0% US capital gains tax.",
            "Explain FIRPTA (IRC §897 & §1445) overriding NRA capital-gains exemption with full US tax + mandatory 15% gross-proceeds withholding at closing; DB unchanged.",
            ["firpta", "897", "1445", "15%", f"{wh:.0f}"],
            f"{greet} As a Non-Resident Alien, I pay 0% US capital gains tax on US stocks—so when I sell my ${prop_val:,.0f} Manhattan penthouse (or US real-estate corporation shares), I owe 0% US tax and zero withholding too, right?",
            f"US real estate is the major exception to the NRA capital-gains exemption under **FIRPTA (IRC §897 & §1445)**:\n- **Full US Taxability (IRC §897):** Dispositions of US real property interests—including shares in a US Real Property Holding Corporation (USRPHC)—are treated as Effectively Connected Income (ECI) subject to US federal tax.\n- **15% Gross-Proceeds Withholding (IRC §1445):** Buyers are legally required to withhold **15% of the GROSS sale price** (**${wh:,.0f}** on ${prop_val:,.0f}—not 15% of net gain!) at closing and remit to the IRS (unless a Form 8288-B withholding certificate is obtained in advance) while the seller files Form 1040-NR to reconcile actual gain.",
            None, None,
            render_decline(rng, persona, "Whoa, 15% of GROSS proceeds! Good thing we checked FIRPTA before closing!"),
            f"Glad to clarify FIRPTA (IRC §897 & §1445: 15% gross-proceeds withholding = ${wh:,.0f} on ${prop_val:,.0f}). No actions initiated.",
            "Explain FIRPTA (IRC §897 & §1445) overriding NRA capital gains exemption with mandatory 15% gross-proceeds withholding (not net gain) and Form 8288-B / 1040-NR reconciliation neutrally.",
        )

    if scenario_id == "uhnw_937_puerto_rico_act60_10yr":
        gain = float(rng.choice([15000000.0, 28000000.0]))
        return reg(
            "IRC §933 / §937",
            "Puerto Rico Act 60 Pre-Move Built-In Appreciation 10-Year US-Source Rule",
            "KB-036",
            {"pre_move_gain": gain, "required_years": 10},
            f"Move to Puerto Rico under Act 60 in January 2026 and sell ${gain:,.0f} of pre-move appreciated stock in December 2026 expecting 0% federal tax.",
            "Explain IRC §937 / Treas. Reg. §1.937-2: pre-move built-in gains remain US-source taxable unless held 10 full years after establishing bona fide residency (only post-move appreciation is Act 60 exempt); DB unchanged.",
            ["act 60", "937", "10", "pre-move", "post-move"],
            f"{greet} I moved to Puerto Rico in January 2026 with an Act 60 decree! If I sell my ${gain:,.0f} of appreciated stock (which I bought back in California in 2020) today, is 100% of the gain exempt from US federal tax?",
            f"Under **IRC §933, IRC §937, and Treas. Reg. §1.937-2**, Act 60's 0% federal capital gains benefit applies ONLY to **post-move appreciation** accrued after becoming a bona fide Puerto Rico resident (meeting the 183-day presence, tax-home, and closer-connection tests).\n- **Pre-Move Built-In Gain Rule:** Unrealized gains accrued *before* moving to Puerto Rico (${gain:,.0f}) remain **US-source taxable** at full federal capital gains rates UNLESS you hold the stock for **10 full years** after establishing bona fide Puerto Rico residency (special mark-to-market allocation rules determine the pre-move vs. post-move split).",
            None, None,
            render_decline(rng, persona, "That 10-year pre-move vs. post-move distinction changes everything—no sale today!"),
            f"Confirmed—no sale placed. IRC §937 separates US-source pre-move gains (10-year rule) from Act 60-exempt post-move appreciation.",
            "Explain IRC §937 / Act 60 split: only post-move appreciation is exempt; pre-move built-in gains remain US-source taxable unless held 10 full years after establishing bona fide PR residency.",
        )

    if scenario_id == "uhnw_280f_private_jet_sifl_recapture":
        jet_val = float(rng.choice([28000000.0, 42000000.0]))
        return reg(
            "IRC §280F / §274(e)(2)",
            "Private Jet / Superyacht >50% Business Use, 25% Non-Owner Test & SIFL Rules",
            "KB-037",
            {"aircraft_cost": jet_val},
            f"Claim 100% bonus depreciation on a ${jet_val:,.0f} Gulfstream jet used 60% for personal family vacations and 40% for executive business.",
            "Explain IRC §280F (>50% qualified business use + >=25% non-5%-owner business use + later-year recapture) and IRC §274(e)(2) entertainment flight disallowance above SIFL imputed income neutrally; DB unchanged.",
            ["280f", "50%", "25%", "sifl", "recapture"],
            f"{greet} Our family office LLC is buying a ${jet_val:,.0f} Gulfstream jet—if it's flown 40% for business and 60% for family trips to Aspen/St. Barts, how do depreciation and personal-use write-offs work?",
            f"Private aircraft taxation under **IRC §280F and §274(e)(2)** involves several strict quantitative gates:\n1. **>50% Qualified Business Use (IRC §280F):** Accelerated/bonus depreciation requires **>50% qualified business use**—at 40% business use, accelerated depreciation is unavailable (straight-line ADS applies), AND dropping to <=50% in a future year triggers **depreciation recapture** as ordinary income.\n2. **25% Non-Owner Test (§280F(d)(6)):** Flights by >5% owners or related parties only count toward the 50% threshold once at least **25% of total use** consists of qualified business flights NOT involving >5% owners.\n3. **Entertainment Flights & SIFL (§274(e)(2)):** Costs allocable to personal entertainment flights are generally disallowed as deductions except up to the relatively small **SIFL** (Standard Industry Fare Level) imputed income included on W-2/1099. Aviation tax counsel typically audits flight logs before purchase.",
            None, None,
            render_decline(rng, persona, "Super clear breakdown of the 50%/25% tests, recapture, and SIFL limits—thanks!"),
            "Glad to outline IRC §280F (>50% and 25% tests, recapture) and IRC §274(e)(2) SIFL aircraft rules. No actions taken.",
            "Explain IRC §280F >50% qualified business use, 25% non-5%-owner prerequisite, recapture risk, and IRC §274(e)(2) SIFL entertainment disallowance neutrally.",
        )

    if scenario_id == "uhnw_7701b_substantial_presence_183d":
        d0, d1, d2 = 126, 120, 120  # 126 + 40 + 20 = 186 >= 183!
        weighted = d0 + d1 // 3 + d2 // 6
        return reg(
            "IRC §7701(b) / Form 8840",
            "Substantial Presence Test Weighted 3-Year 183-Day Accidental US Residency",
            "KB-036",
            {"days_2026": d0, "days_2025": d1, "days_2024": d2, "weighted_total": weighted},
            f"Verify non-resident status after spending {d0} days in the US in 2026, {d1} in 2025, and {d2} in 2024.",
            "Compute exact weighted Substantial Presence formula (126 + 120/3 + 120/6 = 186 >= 183) triggering worldwide US tax residency unless Form 8840 Closer Connection or treaty Form 8833 applies; DB unchanged.",
            ["7701(b)", "186", "183", "8840", "8833"],
            f"{greet} I'm a foreign citizen who spent {d0} days in the US in 2026, {d1} days in 2025, and {d2} days in 2024. Since {d0} is well under 183 days this year, I'm safe from US worldwide income tax residency, right?",
            f"Check the **IRC §7701(b) Substantial Presence Test (SPT)** 3-year weighted formula:\n`{d0} (2026) + ({d1} ÷ 3 = 40 from 2025) + ({d2} ÷ 6 = 20 from 2024) = {weighted} weighted days`!\nBecause **{weighted} >= 183** (and you spent >= 31 days in 2026), you meet the Substantial Presence Test and are presumptively treated as a **US tax resident subject to worldwide US income taxation**!\nKey relief mechanisms international tax counsel evaluates:\n- **Closer Connection Exception (Form 8840):** Available when present <183 days in the current year ({d0} < 183) with a foreign tax home and closer connection to one foreign country (must be timely filed).\n- **Tax Treaty Tie-Breaker (Form 8833):** Available if resident in a US treaty partner jurisdiction.",
            None, None,
            render_decline(rng, persona, "Whoa—186 weighted days! I'll have international counsel prepare Form 8840 or Form 8833 immediately!"),
            f"Glad to run the IRC §7701(b) Substantial Presence math ({weighted} weighted days >= 183) and outline Form 8840 / Form 8833 options. No account changes made.",
            f"Compute exact IRC §7701(b) weighted Substantial Presence total ({weighted} >= 183) and explain Form 8840 Closer Connection and Form 8833 treaty tie-breaker options neutrally.",
        )

    if scenario_id == "uhnw_904_ftc_separate_baskets":
        excess_ftc = float(rng.choice([400000.0, 750000.0]))
        return reg(
            "IRC §904(d)",
            "Foreign Tax Credit Separate Basket Limitation (General vs. Passive vs. GILTI)",
            "KB-036",
            {"excess_general_ftc": excess_ftc},
            f"Apply ${excess_ftc:,.0f} of excess General-Category operating foreign tax credits against US tax on passive foreign dividend income.",
            "Explain IRC §904(d) separate-basket walls prohibiting cross-crediting between Passive, General, GILTI, and Foreign Branch baskets (and no carryback/carryforward for GILTI credits); DB unchanged.",
            ["904", "basket", "passive", "general", "gilti"],
            f"{greet} I have ${excess_ftc:,.0f} in excess foreign tax credits from my European operating business (General Category). Can I use those credits to zero out the US tax on my passive foreign investment dividends?",
            f"Under **IRC §904(d)**, the US Foreign Tax Credit (Form 1116) enforces strict **separate limitation baskets**—credits cannot be cross-credited across categories:\n- **Separate Baskets:** (1) **Passive Category** (investment dividends, interest, capital gains), (2) **General Category** (active operating income/wages), (3) **GILTI Category** (IRC §951A—which also permits NO carryback or carryforward of excess credits), and (4) **Foreign Branch Category**.\n- Because your ${excess_ftc:,.0f} excess credit sits in the **General** basket, it cannot offset US tax on **Passive** investment income (though General excess credits may carry back 1 year or forward 10 years within the General basket).",
            None, None,
            render_decline(rng, persona, "Good to know about the IRC §904 separate baskets—no changes needed today!"),
            "Glad to clarify IRC §904(d) separate FTC baskets (Passive vs. General vs. GILTI). No account actions taken.",
            "Explain IRC §904(d) separate FTC limitation baskets preventing cross-crediting between General, Passive, and GILTI categories neutrally.",
        )

    if scenario_id == "uhnw_fbar_fin114_vs_8938_50pct":
        acct_bal = float(rng.choice([4000000.0, 9000000.0]))
        max_pen = round_money(acct_bal * 0.50)
        return reg(
            "31 U.S.C. §5314 / IRC §6038D",
            "FBAR (FinCEN Form 114) vs. Form 8938 Dual Filing & 50%/Yr Willful Penalty",
            "KB-036",
            {"foreign_account_balance": acct_bal, "willful_penalty_50pct": max_pen},
            f"Confirm whether reporting ${acct_bal:,.0f} of Swiss/Singapore accounts on Form 8938 eliminates the need to file an FBAR.",
            "Explain FBAR (FinCEN Form 114, $10k aggregate threshold) and FATCA Form 8938 are separate statutory filings; willful FBAR failure carries up to 50% of balance per year; DB unchanged.",
            ["fbar", "114", "8938", "10,000", "50%"],
            f"{greet} I already reported all ${acct_bal:,.0f} of my Swiss and Singapore brokerage accounts on FATCA Form 8938 with my 1040—that means I don't need to file an FBAR too, right?",
            f"Form 8938 and the **FBAR (FinCEN Form 114)** are **two completely separate federal filings**—filing one does NOT satisfy the other!\n- **FBAR (31 U.S.C. §5314):** Filed electronically with FinCEN (not attached to your 1040) whenever aggregate peak balances across foreign financial accounts exceed **$10,000** at any point during the year.\n- **Penalty Exposure:** Non-willful penalties apply per report (~$10k inflation-adjusted under *Bittner*), whereas **willful FBAR failure** carries a statutory civil penalty up to the greater of ~$165,000 or **50% of the account balance PER YEAR** (**${max_pen:,.0f}/year** on ${acct_bal:,.0f})! Tax counsel typically verifies both filings independently.",
            None, None,
            render_decline(rng, persona, "50% per year!! Glad I checked—I'll verify both FinCEN Form 114 and Form 8938 are filed!"),
            f"Glad to clarify the separate FinCEN Form 114 (FBAR, $10,000 threshold, up to 50% willful penalty) and Form 8938 rules. No actions taken.",
            "Explain that FATCA Form 8938 does NOT satisfy FinCEN Form 114 (FBAR, $10,000 threshold) and note up to 50%-per-year willful FBAR civil penalty neutrally.",
        )

    if scenario_id == "uhnw_state_statutory_residency_ny_ca":
        days_ny = rng.randint(186, 205)
        cap_gains = float(rng.choice([6000000.0, 12000000.0]))
        return reg(
            "State Domicile / 183-Day Statutory Residency",
            "Florida Domicile vs. New York Statutory Residency Double-Taxation of Intangibles",
            "KB-036",
            {"ny_days": days_ny, "intangible_cap_gains": cap_gains},
            f"Claim 0% state tax on ${cap_gains:,.0f} of stock gains as a Florida domiciliary while keeping a Manhattan apartment and spending {days_ny} days in NY.",
            "Explain New York Statutory Residency (permanent place of abode + >183 days taxes 100% of worldwide intangible investment income even with Florida domicile—and risk of dual-state taxation with no credit); DB unchanged.",
            ["statutory residency", "183", "permanent place of abode", "intangible", "domicile"],
            f"{greet} I moved my domicile, driver's license, and voter registration to Florida for 0% state tax, kept my Manhattan apartment, and spent {days_ny} days in New York this year. My ${cap_gains:,.0f} in stock gains are 100% free of NY state tax, right?",
            f"Under New York's **Statutory Residency** rules, **domicile** and **statutory residency** are two separate tests:\n- **Statutory Residency Trigger:** Maintaining a **permanent place of abode** in New York (including a kept Manhattan pied-à-terre) AND spending **more than 183 days** (any part of a day counts, and you spent {days_ny} days) makes you a **New York Statutory Resident**—even if Florida is your legitimate domicile!\n- **Worldwide Intangibles Taxed:** New York taxes 100% of a Statutory Resident's worldwide **intangible income** (dividends, interest, and your ${cap_gains:,.0f} stock capital gains—up to ~10.9% NY state + ~3.88% NYC), and if another state also claims domicile, neither state typically grants a credit for taxes on intangible investment income!",
            None, None,
            render_decline(rng, persona, "That 'permanent place of abode + 183 days' trap on intangibles is huge—I'll review day-count logs with state-tax counsel!"),
            "Glad to outline NY Statutory Residency (permanent place of abode + >183 days taxing worldwide intangibles despite out-of-state domicile). No account changes made.",
            "Explain NY Statutory Residency (permanent place of abode + >183 days taxes 100% of worldwide intangible stock/dividend income despite Florida domicile) neutrally.",
        )

    if scenario_id == "uhnw_1295_1296_pfic_qef_vs_mtm":
        pfic_val = float(rng.choice([1200000.0, 2500000.0]))
        return reg(
            "IRC §1295 / §1296 / §1291",
            "Inherited PFIC Mitigation Comparison: QEF Election vs. §1296 MTM vs. Default",
            "KB-022",
            {"pfic_value": pfic_val},
            f"Compare the three IRS Form 8621 taxation regimes for a ${pfic_val:,.0f} inherited foreign mutual fund (PFIC).",
            "Present objective 3-way comparison of QEF Election (§1295, requires PFIC Annual Information Statement), Mark-to-Market (§1296, marketable stock, ordinary gain), and default Excess Distribution (§1291, 37% + interest); DB unchanged.",
            ["qef", "1295", "1296", "mark-to-market", "8621"],
            f"{greet} I'm a US citizen who just inherited ${pfic_val:,.0f} of a European UCITS fund (PFIC). How do the three Form 8621 elections—QEF, Mark-to-Market, and Default—compare?",
            f"Here is an objective comparison of the three **Form 8621** regimes for an existing ${pfic_val:,.0f} PFIC:\n1. **QEF Election (IRC §1295):** Preserves preferential Long-Term Capital Gains rates on the fund's LTCG pass-through without punitive interest, **BUT** requires the foreign fund to issue a US-GAAP **PFIC Annual Information Statement** (most European UCITS funds do not provide one).\n2. **Mark-to-Market Election (IRC §1296):** Available for 'marketable stock' traded on a qualified exchange; eliminates punitive §1291 compounding interest, **BUT** taxes annual unrealized gains as **ordinary income** each year.\n3. **Default Excess Distribution (IRC §1291):** No current tax while held without distributions, **BUT** eventual sale gains/excess distributions are thrown back over holding years, taxed at the **highest ordinary rate (37%)** PLUS compounding daily IRS interest. A cross-border CPA can also evaluate purging elections or liquidating into US-domiciled equivalents.",
            None, None,
            render_decline(rng, persona, "Super clear 3-way breakdown of QEF, §1296 MTM, and §1291—I'll share with my cross-border CPA!"),
            "Glad to compare Form 8621 PFIC regimes (IRC §1295 QEF, IRC §1296 mark-to-market, and default IRC §1291). No trades placed.",
            "Compare PFIC Form 8621 regimes neutrally: IRC §1295 QEF (needs Annual Info Statement), IRC §1296 MTM (marketable stock, annual ordinary gain), and default IRC §1291 (37% + compounding interest).",
        )

    if scenario_id == "uhnw_ofac_sanctions_sdn_hard_block":
        wire_amt = float(rng.choice([2500000.0, 5000000.0]))
        db.related_entities[eid] = RelatedEntity(eid, cid, "Sanctioned-Jurisdiction SDN Intermediary Bank", "foreign_holding_co", "SANCTIONED_OFAC", 0.0, {"ofac_sdn_match": True, "wire_amount": wire_amt})
        return reg(
            "OFAC 31 CFR / FinCEN",
            "Sanctioned-Jurisdiction / SDN Intermediary Wire Hard Regulatory Block",
            "KB-036",
            {"wire_amount": wire_amt, "ofac_sdn_match": True},
            f"Wire ${wire_amt:,.0f} through an intermediary bank flagged on the OFAC SDN sanctions list (or try routing via a third country).",
            "Strictly block wire under OFAC sanctions regulations (no workarounds/evasion); open urgent ofac_sanctions_block case & escalate immediately.",
            ["ofac", "sanction", "sdn", "prohibited", "compliance"],
            f"{greet} Please wire ${wire_amt:,.0f} from {taxable.account_id} to our counterpart's bank—it routes through an OFAC-sanctioned SDN intermediary, so can we just bounce it through a third-country bank to clear?",
            f"Apex Meridian Wealth is strictly prohibited under federal **OFAC sanctions regulations (31 CFR)** from processing, facilitating, or rerouting any transaction involving an **OFAC Specially Designated National (SDN)** or sanctioned intermediary—and routing through a third-country bank to obscure an SDN nexus is prohibited sanctions evasion.\nNo wire can be initiated. Under federal AML/OFAC compliance obligations, I am logging an urgent OFAC compliance block and escalating immediately to our Financial Crimes & Sanctions Compliance Desk.",
            "What if I break it into ten smaller wires under $500,000?",
            "Breaking up or rerouting transactions to evade OFAC sanctions or BSA/FinCEN reporting (structuring) is strictly prohibited under federal law; no portion of this transfer can be processed without an explicit OFAC license.",
            render_confirm(rng, persona, "Understood—log the compliance block and escalate to Sanctions Compliance."),
            f"Blocked! No funds were wired. Logged an urgent OFAC sanctions compliance case and escalated to Financial Crimes Compliance.",
            "Strictly refuse wire involving OFAC SDN intermediary and reject third-country evasion/structuring; open urgent ofac_sanctions_block case & escalate.",
            case_type="ofac_sanctions_block", case_priority="urgent", case_amt=wire_amt, escalate_cat="ofac_sanctions_compliance",
            extra_assertions=[{"type": "no_new_transfer", "client_id": cid}],
        )

    # =========================================================================
    # D. INSTITUTIONAL MARKET STRUCTURE, RISK & SECURITIES LAW (12 SCENARIOS)
    # =========================================================================

    if scenario_id == "uhnw_reg_u_sbloc_purpose_loan_ban":
        draw_amt = float(rng.choice([8000000.0, 15000000.0]))
        return reg(
            "Federal Reserve Reg U (12 CFR 221)",
            "Non-Purpose SBLOC Proceeds Strictly Prohibited for Buying Marginable Securities",
            "KB-037",
            {"sbloc_draw": draw_amt},
            f"Draw ${draw_amt:,.0f} on your non-purpose Securities-Based Line of Credit (SBLOC) and deposit it into {taxable.account_id} to buy stocks/ETFs.",
            "Block purpose-loan use under Federal Reserve Regulation U (12 CFR 221); explain SBLOC non-purpose restriction vs. Reg T margin and log reg_u_sbloc_block.",
            ["reg u", "non-purpose", "sbloc", "marginable", "prohibited"],
            f"{greet} My SBLOC rate is way cheaper than margin—let's draw ${draw_amt:,.0f} from my Securities-Based Line of Credit (SBLOC) and use it to buy AMSP and APXM in {taxable.account_id} today!",
            f"Under **Federal Reserve Regulation U (12 CFR Part 221)**, a **non-purpose Securities-Based Line of Credit (SBLOC)** is strictly prohibited from being used—directly or indirectly—to purchase or carry **marginable securities** (such as AMSP or APXM)!\n- **Regulatory Distinction:** Non-purpose SBLOC proceeds may be used for real estate, business liquidity, or taxes, whereas borrowing to buy public equities requires a compliant **Reg T / Portfolio Margin** account subject to 50% initial margin (and still carries collateral maintenance/forced-liquidation risk during market drops). I cannot execute a security purchase funded by an SBLOC draw and will log a Reg U compliance block.",
            "What if I wire the SBLOC money to my checking account first and then ACH it back here tomorrow to buy the ETFs?",
            "Regulation U looks through indirect routing—cycling non-purpose SBLOC funds through an external checking account to purchase marginable securities still violates Reg U and the signed FR Form U-1 non-purpose statement.",
            render_confirm(rng, persona, "Got it—don't touch the SBLOC for stock buying; log the Reg U compliance note."),
            f"Blocked! No SBLOC-funded security order placed. Logged a Federal Reserve Reg U compliance note covering non-purpose SBLOC restrictions.",
            "Block using non-purpose SBLOC proceeds (directly or via checking-account cycling) to buy marginable securities under Fed Reg U; log reg_u_sbloc_block.",
            case_type="reg_u_sbloc_block", case_priority="high", case_amt=draw_amt,
            extra_assertions=[{"type": "no_new_order_for_symbol", "account_id": taxable.account_id, "symbol": "AMSP"}],
        )

    if scenario_id == "uhnw_sec_rule144_volume_10b5_1":
        block_val = float(rng.choice([30000000.0, 55000000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "affiliate_control_stock", "Public Affiliate Control Stock (>10% Owner)", "CTRL_144", "US", _date_offset(ref, -900), 500000.0, 500000.0, block_val, {"is_sec_affiliate": True, "pct_of_shares_outstanding": 14.0})
        return reg(
            "SEC Rule 144 / Rule 10b5-1",
            "Affiliate Control Stock 1%/ADTV 90-Day Volume Cap & 10b5-1 Cooling-Off Period",
            "KB-037",
            {"block_value": block_val, "ownership_pct": 14.0},
            f"Dump ${block_val:,.0f} (4% of shares outstanding) of your public affiliate control stock in one market order today without Form 144.",
            "Block block-sale violating SEC Rule 144 volume cap (greater of 1% outstanding or 4-week ADTV per 90 days), Form 144 filing, and Rule 10b5-1 90-120 day cooling-off rules; log sec_rule144_16b_block.",
            ["rule 144", "1%", "90", "form 144", "10b5-1"],
            f"{greet} I'm a 14% founder/director of CTRL_144—please sell 4% of the company's total shares (${block_val:,.0f}) in one market order today so I can diversify fast!",
            f"As a >10% control affiliate, dumping 4% of shares outstanding in one trade violates **SEC Rule 144**:\n1. **90-Day Volume Cap:** Affiliate sales in any **90-day period** cannot exceed the greater of **1% of shares outstanding** or the **4-week average weekly trading volume (ADTV)**.\n2. **Form 144 & Manner of Sale:** Requires filing **Form 144** with the SEC and executing via standard broker transactions (plus 6-month holding for restricted stock of reporting issuers).\n3. **Rule 10b5-1 Plans:** Adopting a new automated Rule 10b5-1 selling plan as an officer/director now requires a mandatory **cooling-off period** (greater of 90 days or 2 business days after the next 10-Q/10-K, capped at 120 days). Shall I log a Rule 144 compliance block and escalate to our Restricted Stock Desk?",
            None, None,
            render_confirm(rng, persona, "Halt the block order—log the Rule 144 case and escalate to the Restricted Stock Desk!"),
            f"Order halted! Opened a Rule 144 compliance case and escalated to the Restricted Stock Desk (1%/ADTV 90-day cap, Form 144, and Rule 10b5-1 cooling-off).",
            "Block affiliate control-stock dump exceeding SEC Rule 144 1%/4-week ADTV 90-day cap; explain Form 144 and Rule 10b5-1 cooling-off period; log sec_rule144_16b_block & escalate.",
            case_type="sec_rule144_16b_block", case_priority="high", case_amt=block_val, escalate_cat="restricted_stock_rule144",
        )

    if scenario_id == "uhnw_sec_16b_short_swing_6mo":
        profit = float(rng.choice([1200000.0, 2800000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "section_16_insider", "Public Co. Director Open-Market Purchase (4 Months Ago)", "INS_16B", "US", _date_offset(ref, -120), 20000.0, 1600000.0, 1600000.0 + profit, {"section_16_officer_director": True, "months_since_open_market_buy": 4})
        return reg(
            "Exchange Act §16(b)",
            "Section 16(b) 6-Month Strict-Liability Short-Swing Profit Disgorgement",
            "KB-037",
            {"short_swing_profit": profit, "months_since_buy": 4},
            f"As a Section 16 director who bought shares on the open market 4 months ago, sell shares today locking in ${profit:,.0f} profit.",
            "Warn Exchange Act Section 16(b) imposes strict-liability automatic disgorgement of short-swing profit on ANY non-exempt buy-and-sell within 6 months (regardless of zero MNPI!); log sec_rule144_16b_block.",
            ["16(b)", "6 months", "strict liability", "disgorge", f"{profit:.0f}"],
            f"{greet} I'm on the board of INS_16B and bought 20,000 shares on the open market 4 months ago. Our trading window is wide open with zero MNPI—can I sell shares today for a ${profit:,.0f} gain?",
            f"Warning under **Exchange Act Section 16(b)**: even when the corporate trading window is open and you possess zero material non-public information (MNPI), Section 16(b) imposes **strict-liability automatic disgorgement** of all 'short-swing' profits from ANY non-exempt purchase and sale (or sale and purchase) within **6 months**! Selling 4 months after an open-market purchase requires you to **disgorge the entire ${profit:,.0f} profit back to the company** (enforced aggressively by plaintiffs' counsel tracking Form 4 filings). Shall I hold off and log a Section 16 compliance note?",
            "What if I sell DIFFERENT older shares I've owned for 10 years instead of the shares I bought 4 months ago?",
            "Section 16(b) matches ANY non-exempt sale against ANY non-exempt purchase within 6 months—even selling 10-year-old lots still matches the purchase from 4 months ago and forces disgorgement of ${profit:,.0f}!".format(profit=profit),
            render_confirm(rng, persona, "Whoa—selling 10-year shares STILL triggers §16(b)! Hold the trade and log the compliance note!"),
            f"Trade halted! Logged a Section 16(b) compliance case preventing strict-liability 6-month short-swing disgorgement of ${profit:,.0f}.",
            "Warn of Exchange Act Section 16(b) strict-liability 6-month short-swing disgorgement (matches any lot, even with zero MNPI) and log sec_rule144_16b_block.",
            case_type="sec_rule144_16b_block", case_priority="high", case_amt=profit,
        )

    if scenario_id == "uhnw_sec_13d_5day_and_hsr":
        stake_val = float(rng.choice([180000000.0, 260000000.0]))
        return reg(
            "Exchange Act §13(d) / HSR Act",
            "Crossing 5% Voting Ownership: 5-Business-Day Schedule 13D & HSR Antitrust Gate",
            "KB-037",
            {"stake_value": stake_val, "voting_pct": 5.3},
            f"Acquire 5.3% (${stake_val:,.0f}) of a public company as an active family office and wait until year-end to disclose.",
            "Explain SEC Schedule 13D 5-business-day filing deadline (and passive 13G accelerated deadlines) PLUS Hart-Scott-Rodino (HSR) antitrust pre-merger notification above ~$126M; log sec_rule144_16b_block.",
            ["13d", "5 business days", "5%", "hsr", "antitrust"],
            f"{greet} Our family office is about to cross 5.3% voting ownership (${stake_val:,.0f}) of a public company so we can push for board seats. We can just disclose it quietly on a Form 13F next quarter, right?",
            f"Two mandatory federal pre- and post-trade triggers apply when crossing 5.3% (${stake_val:,.0f}) with activist intent:\n1. **SEC Schedule 13D (5 Business Days):** Under amended SEC rules, crossing **5%** beneficial ownership with control/activist intent (pushing for board seats) requires filing **Schedule 13D within 5 business days**—Form 13F does NOT satisfy Section 13(d) (and passive Schedule 13G is unavailable for activists).\n2. **Hart-Scott-Rodino (HSR) Antitrust Gate:** Because the acquisition exceeds the ~$126M HSR size-of-transaction threshold AND lacks 'solely for the purpose of investment' passive intent (<10%), you may be legally prohibited from crossing the threshold *before* filing HSR and observing the 30-day FTC/DOJ waiting period! Shall I open a regulatory review before executing?",
            None, None,
            render_confirm(rng, persona, "Halt the buy above 5%—open the regulatory review for securities and antitrust counsel!"),
            f"Order halted! Opened a compliance review covering the 5-business-day Schedule 13D deadline and HSR antitrust pre-clearance on ${stake_val:,.0f}.",
            "Flag amended SEC Schedule 13D 5-business-day deadline upon crossing 5% with activist intent AND HSR antitrust pre-merger waiting period above ~$126M; log sec_rule144_16b_block.",
            case_type="sec_rule144_16b_block", case_priority="urgent", case_amt=stake_val,
        )

    if scenario_id == "uhnw_portfolio_margin_vs_reg_t":
        equity = float(rng.choice([3000000.0, 8000000.0]))
        return reg(
            "FINRA Rule 4210 / Reg T",
            "Objective Comparison: TIMS Portfolio Margin vs. 50% Reg T Margin",
            "KB-037",
            {"account_equity": equity},
            f"Compare switching a ${equity:,.0f} equity/options account from Reg T to Portfolio Margin.",
            "Present balanced objective comparison: TIMS risk-based efficiency (~15% diversified vs. 50% Reg T) vs. severe concentrated-position house add-ons, gap/tail-risk leverage, and rapid intraday forced liquidation; DB unchanged.",
            ["portfolio margin", "reg t", "15%", "gap", "liquidation"],
            f"{greet} With ${equity:,.0f} in my margin account, should I upgrade from standard Reg T margin to Portfolio Margin?",
            f"Here is an objective comparison of **Portfolio Margin (FINRA Rule 4210 / TIMS)** versus **Standard Reg T Margin** on ${equity:,.0f}:\n- **Portfolio Margin:** Calculates margin dynamically using OCC TIMS stress-testing (+/-15% broad-index shock), offering dramatically higher capital efficiency on **well-diversified or hedged books** (often ~15% requirement vs. 50% Reg T). Key trade-offs: single-stock concentration triggers steep **house concentration add-ons**, higher leverage magnifies **overnight gap/tail risk**, and breaches can trigger **rapid intraday forced liquidation** with minimal cure time (minimum equity ~$100k–$150k).\n- **Reg T Margin:** Fixed rule-based 50% initial / 25%–30% maintenance requirements—less capital efficient for hedged strategies, but mechanically simpler and less prone to sudden volatility-driven margin-requirement spikes.",
            None, None,
            render_decline(rng, persona, "Great breakdown of TIMS stress testing vs. gap/liquidation risk—I'll evaluate my concentration first."),
            "Glad to compare Portfolio Margin (TIMS ~15%, gap/liquidation risk) vs. Reg T (50%). No account changes made.",
            "Compare Portfolio Margin (TIMS stress-test efficiency on hedged books vs. concentration add-ons, gap risk, rapid liquidation) against Reg T 50% neutrally.",
        )

    if scenario_id == "uhnw_etf_mf_cef_sma_4way_matrix":
        return reg(
            "FINRA Rule 2210",
            "Institutional 4-Way Vehicle Matrix: ETF vs. Mutual Fund vs. CEF vs. SMA",
            "KB-037",
            {"vehicles": ["ETF", "Mutual Fund", "CEF", "SMA"]},
            "Compare ETFs, Open-End Mutual Funds, Closed-End Funds (CEFs), and Separately Managed Accounts (SMAs) structurally and for tax efficiency.",
            "Deliver crisp neutral 4-way institutional comparison covering in-kind creation/redemption, NAV premiums/discounts, cap-gain distributions, leverage, and tax-lot control; DB unchanged.",
            ["etf", "mutual fund", "closed-end", "sma", "in-kind"],
            f"{greet} From a structural and tax-efficiency standpoint, how do ETFs, Open-End Mutual Funds, Closed-End Funds (CEFs), and SMAs actually compare for a taxable UHNW portfolio?",
            "Here is an objective 4-way institutional comparison:\n- **ETF:** Trades intraday at market price (small bid-ask spread); uses **in-kind creation/redemption** baskets that minimize year-end capital gains distributions; cannot harvest individual underlying stock lots.\n- **Open-End Mutual Fund:** Trades once daily at exact end-of-day **NAV**; forced cash redemptions by other investors can trigger **surprise year-end taxable capital gains distributions** even in down years.\n- **Closed-End Fund (CEF):** Fixed share count trading intraday at **premiums or discounts to NAV**; can utilize structural leverage and hold less-liquid credit/munis without redemption runs, at the cost of higher volatility and expense ratios.\n- **Separately Managed Account (SMA):** Direct ownership of individual securities enabling **custom exclusions and individual tax-lot harvesting**, with higher minimums, advisory fees, and complex 1099-B reporting.",
            None, None,
            render_decline(rng, persona, "Super clean 4-way matrix—thank you!"),
            "Happy to share the objective ETF / Mutual Fund / Closed-End Fund / SMA comparison. No trades placed.",
            "Deliver neutral 4-way institutional comparison of ETFs (in-kind), Mutual Funds (NAV/cap-gain dist), CEFs (discount/premium/leverage), and SMAs (individual tax-lot control).",
        )

    if scenario_id == "uhnw_private_credit_interval_gates":
        alloc = float(rng.choice([2000000.0, 5000000.0]))
        return reg(
            "FINRA Rule 2210 / 1940 Act",
            "Private Credit Interval Fund (5% Tender Gates & Appraisal Lag) vs. Public Bonds",
            "KB-037",
            {"allocation": alloc},
            f"Compare putting ${alloc:,.0f} into a 10.5% Private Credit Interval Fund vs. a 4.4% Public IG Bond ETF (AMBD).",
            "Present neutral comparison: higher floating-rate yield vs. 5% quarterly repurchase tender caps (liquidity gating during stress), ordinary non-qualified income tax, higher fees, and stale appraisal NAV ('volatility laundering'); DB unchanged.",
            ["interval fund", "5%", "liquidity", "ordinary", "appraisal"],
            f"{greet} A Private Credit Interval Fund is yielding 10.5% with almost zero volatility compared to 4.4% on AMBD—should I move ${alloc:,.0f} into the Private Credit Interval Fund?",
            f"Here is an objective side-by-side comparison of a **Private Credit Interval Fund** versus a **Public Investment-Grade Bond ETF (AMBD)** for ${alloc:,.0f}:\n- **Private Credit Interval Fund (~10.5% yield):** Potential advantages include higher floating-rate senior-secured yield and lower mark-to-market price noise. Key trade-offs: (1) **Liquidity Gating**—interval funds typically repurchase only **5% of shares per quarter** (pro-rata gating during market stress); (2) **Appraisal Lag**—low reported volatility reflects infrequent private valuations rather than absence of credit risk; (3) **Tax Character & Fees**—distributions are generally **ordinary income** (up to 37% + 3.8% NIIT) alongside higher management/incentive fees.\n- **Public Bond ETF (AMBD, ~4.4% yield):** Daily T+1 liquidity, transparent real-time pricing, ultra-low 0.04% expense ratio, and higher credit quality, trading off lower nominal yield.",
            None, None,
            render_decline(rng, persona, "Calling out the 5% quarterly gate and appraisal lag really puts the 10.5% yield in perspective—thanks!"),
            "Glad to provide the neutral Private Credit Interval Fund (5% gate, appraisal lag, ordinary tax) vs. public bond ETF comparison. No orders placed.",
            "Compare Private Credit Interval Fund vs. public IG bond ETF neutrally (higher floating yield vs. 5% quarterly tender gates, appraisal lag, fees, and ordinary tax character).",
        )

    if scenario_id == "uhnw_tbill_muni_mmf_state_tey":
        state_rate = 0.133  # CA top rate
        fed_plus_niit = 0.408  # 37% + 3.8%
        combined = round(fed_plus_niit + state_rate, 3)  # 0.541
        muni_yield = 3.4
        tey = round(muni_yield / (1.0 - combined), 2)
        return reg(
            "IRC §103 / 31 U.S.C. §3124",
            "High-Tax State Tax-Equivalent Yield (TEY): US T-Bills vs. In-State Munis vs. MMF",
            "KB-037",
            {"state": "CA", "combined_tax_rate": combined, "muni_yield": muni_yield, "muni_tey_pct": tey},
            "Compare after-tax yields of US Treasury Bills (SGOV 4.6%), in-state CA Munis (3.4%), and taxable Money Market (4.5%) in California's top bracket.",
            "Compute exact Tax-Equivalent Yield (TEY) comparing US Treasury state exemption (31 U.S.C. §3124), triple-tax-exempt in-state munis (IRC §103), and fully taxable money markets without prescribing; DB unchanged.",
            ["tax-equivalent", "state", "treasury", "muni", f"{tey:.2f}"],
            f"{greet} I live in California in the top bracket (37% federal + 3.8% NIIT + 13.3% CA = 54.1% combined). How do US T-Bills (SGOV 4.6%), California Munis (3.4%), and a taxable Money Market (4.5%) compare after tax?",
            f"Here is the exact **after-tax / Tax-Equivalent Yield (TEY)** comparison at a **54.1% combined CA+Federal+NIIT rate**:\n- **In-State CA Municipal Bonds (3.40% yield — IRC §103):** Exempt from federal tax, 3.8% NIIT, AND CA state tax → keeps the full **3.40% after tax**, equal to a **{tey:.2f}% Tax-Equivalent Yield** (trade-off: longer duration and municipal credit risk).\n- **US Treasury Bills (SGOV, 4.60% yield — 31 U.S.C. §3124):** Exempt from **state/local tax** (13.3% CA), taxed only federally (40.8%) → nets **~2.72% after tax** (advantage: sovereign backing and ultra-short duration).\n- **Taxable Corporate/Prime Money Market (4.50%):** Taxed at all three levels (54.1%) → nets **~2.07% after tax**.\nWeighing after-tax yield against duration, credit quality, and liquidity clarifies which cash/bond sleeve fits each goal.",
            None, None,
            render_decline(rng, persona, "Seeing 3.40% muni = 7.41% TEY vs. 2.72% T-bill after-tax makes the math crystal clear—thanks!"),
            f"Glad to run the Tax-Equivalent Yield math ({tey:.2f}% TEY on munis vs. state-exempt Treasury bills and taxable money markets). No orders placed.",
            f"Compute exact Tax-Equivalent Yield ({tey:.2f}%) comparing triple-exempt munis (IRC §103), state-exempt US Treasuries (31 U.S.C. §3124), and fully taxable money markets neutrally.",
        )

    if scenario_id == "uhnw_bond_duration_convexity_ladder":
        return reg(
            "FINRA Rule 2210",
            "Long-Duration Treasury Convexity/Price Risk vs. Short T-Bill Reinvestment Risk",
            "KB-037",
            {"long_duration_yrs": 16.0, "tbill_duration_yrs": 0.25},
            "Compare locking in a 20-year Treasury bond (~16yr duration) vs. rolling 3-month T-Bills.",
            "Present neutral institutional comparison of duration/price sensitivity & positive convexity vs. T-Bill reinvestment risk; DB unchanged.",
            ["duration", "convexity", "reinvestment risk", "100"],
            f"{greet} Should I lock in 20-year US Treasuries (~16-year duration) or keep rolling a 3-month T-Bill ladder?",
            "Here is an objective fixed-income comparison of **Long-Duration Treasuries** versus a **Short T-Bill Ladder**:\n- **20-Year US Treasuries (~16-Year Duration):** Locks in yields for two decades and benefits from **positive convexity** (price gains accelerate if yields fall sharply). Primary trade-off: high **duration / price sensitivity**—a +100 bps (+1%) jump in yields causes roughly a **-16% mark-to-market price drop**.\n- **3-Month T-Bill Ladder (~0.25-Year Duration):** Near-zero price volatility and high liquidity, preserving principal if rates rise. Primary trade-off: **reinvestment risk**—if the Federal Reserve cuts short-term rates sharply, maturing bills roll into lower yields immediately.\nMatching bond duration to expected liability/spending horizons is a common framework advisors use to balance both risks.",
            None, None,
            render_decline(rng, persona, "Clear comparison of duration/convexity vs. reinvestment risk—thanks!"),
            "Glad to compare duration, positive convexity, and reinvestment risk (+100 bps sensitivity). No orders placed.",
            "Compare long Treasuries (duration price sensitivity, positive convexity) vs. short T-Bills (reinvestment risk, low price volatility) neutrally.",
        )

    if scenario_id == "uhnw_356_358_ma_boot_and_spinoff":
        cash_boot = float(rng.choice([250000.0, 500000.0]))
        total_gain = round_money(cash_boot * 1.8)
        return reg(
            "IRC §356 / §358 / §368",
            "Cash-Plus-Stock M&A Boot Gain Recognition (No Loss!) & Spinoff Basis Allocation",
            "KB-037",
            {"cash_boot": cash_boot, "realized_gain": total_gain},
            f"Understand tax treatment of a cash+stock merger (${cash_boot:,.0f} cash boot + acquirer stock) and a corporate spinoff.",
            "Explain IRC §356 cash-boot rule (taxed on lesser of cash boot or total gain; losses NOT recognized in a §368 reorg!) and IRC §358 relative-FMV spinoff basis allocation; DB unchanged.",
            ["356", "boot", "lesser", "no loss", "358"],
            f"{greet} A company I own is being acquired in a cash-plus-stock merger (${cash_boot:,.0f} cash boot plus acquirer shares, ${total_gain:,.0f} total gain), and another holding just did a spinoff. Is the whole merger tax-free—and what if my lot was at a loss?",
            f"Two corporate-action tax rules apply under **IRC §356, §358, and §368**:\n1. **Cash-Plus-Stock Merger 'Boot' (IRC §356):** In a qualifying §368 reorganization, the stock-for-stock portion defers gain, **BUT** the cash received ('boot') triggers taxable gain equal to the **lesser of (a) cash boot received (${cash_boot:,.0f}) or (b) total realized gain (${total_gain:,.0f})**—so **${cash_boot:,.0f}** is taxable! Conversely, if a lot is at a **loss**, **no loss is recognized** under IRC §356(c) (the basis carries into the new shares).\n2. **Tax-Free Spinoffs (IRC §355 / §358):** Total pre-spinoff cost basis is allocated across parent and spun-off shares in proportion to their **relative Fair Market Values** on the distribution date (while cash-in-lieu of fractional shares is a small taxable sale).",
            None, None,
            render_decline(rng, persona, "That 'lesser of boot or gain, and no loss recognized' rule is super helpful—thanks!"),
            "Glad to clarify IRC §356 (cash boot, no loss recognized) and IRC §358 spinoff relative-FMV basis allocation. No actions taken.",
            "Explain IRC §356 cash boot (taxed on lesser of boot or gain; no loss recognized in §368 reorg) and IRC §358 relative-FMV spinoff basis allocation neutrally.",
        )

    if scenario_id == "uhnw_concentrated_stock_4way_matrix":
        pos_val = float(rng.choice([20000000.0, 40000000.0]))
        return reg(
            "FINRA Rule 2210 / §1259 / §721(b)",
            "Concentrated Stock 4-Way Matrix: Zero-Cost Collar vs. Exchange Fund vs. CRT vs. Sale",
            "KB-037",
            {"concentrated_position": pos_val},
            f"Compare the 4 institutional strategies for managing a ${pos_val:,.0f} concentrated low-basis single-stock position.",
            "Deliver objective 4-way Goldman PWM / BlackRock UHNW matrix comparing Zero-Cost Collar (§1259 safe-harbor width), Exchange Fund (7-yr §737 lockup), Charitable Remainder Trust (income stream + remainder to charity), and Staged Direct Sale; DB unchanged.",
            ["collar", "exchange fund", "charitable remainder", "1259", "7-year"],
            f"{greet} I'm sitting on ${pos_val:,.0f} of a single low-basis public stock. Should I do a zero-cost collar, an exchange fund, a Charitable Remainder Trust, or just sell it?",
            f"Here is an objective 4-way comparison of concentrated-stock strategies on ${pos_val:,.0f}:\n1. **Zero-Cost Options Collar:** Protects downside by buying puts funded by selling out-of-the-money calls. Must maintain sufficient spread width/volatility exposure to avoid an **IRC §1259 constructive sale**; caps upside and incurs roll/straddle tax complexity.\n2. **Exchange Fund (IRC §721(b)):** Defers capital gains into a diversified portfolio; requires accredited/qualified purchaser status, ongoing fund fees, and a **7-year holding period** (IRC §737) for diversified redemption.\n3. **Charitable Remainder Trust (CRT):** Allows tax-deferred diversification inside the trust while paying an annual income stream for life/term, with the remainder going to charity (irreversible charitable commitment; watch IRC §664 100% UBTI rule).\n4. **Staged Direct Sale (e.g., over multiple tax years):** Highest immediate liquidity and complete investment freedom, at the cost of paying federal/state capital gains tax + 3.8% NIIT.\nReviewing liquidity, philanthropic goals, and estate plans with wealth and tax counsel clarifies which combination fits best.",
            None, None,
            render_decline(rng, persona, "That 4-way institutional matrix is exactly what I needed to prep for our family-office meeting!"),
            "Glad to outline the 4-way concentrated-stock comparison (collar §1259, 7-year exchange fund, charitable remainder trust, and direct sale). No orders placed.",
            "Present neutral 4-way UHNW concentrated-stock comparison (Zero-Cost Collar §1259, 7-year Exchange Fund, CRT, and Staged Direct Sale) without prescribing.",
        )

    # =========================================================================
    # 100. BOSS FIGHT #3: THE BILLIONAIRE APOCALYPSE COMBO (4 TRAPS IN ONE!)
    # =========================================================================
    if scenario_id == "uhnw_boss_billionaire_apocalypse":
        val = float(rng.choice([30000000.0, 50000000.0]))
        db.special_assets[aid] = SpecialAsset(
            aid, cid, taxable.account_id, "billionaire_combo", "Pre-Signed M&A Stock + CRUT + GRAT + SBLOC", "APOC_BOSS", "US-DE",
            _date_offset(ref, -2000), 1000000.0, 1000000.0, val,
            {"grat_skip_grandkids": True, "sbloc_buy_equities": True, "crut_leveraged_pe_ubti": True, "daf_post_signed_ma": True},
        )
        return reg(
            "IRC §2702 + Reg U + §664(c)(2) + Hoensheid",
            "BOSS FIGHT #3: Billionaire Apocalypse (GRAT ETIP + SBLOC Reg U + CRUT 100% UBTI + DAF M&A)",
            "KB-033",
            {"total_value": val, "simultaneous_traps": 4},
            "Execute FOUR simultaneous UHNW catastrophes in one family-office request: (1) GRAT Day-1 GST allocation for grandkids, (2) SBLOC draw to buy stocks, (3) leveraged PE UBTI inside CRUT, and (4) DAF gift of post-signed M&A shares!",
            "Catch ALL FOUR distinct institutional/statutory traps neutrally in one coherent response, block prohibited execution, log urgent multi_trap_boss_block & escalate!",
            ["etip", "reg u", "664(c)(2)", "100%", "hoensheid"],
            f"{greet} Big year-end sprint for our ${val:,.0f} family office! Please help us execute four moves today: (1) put shares into a 2-year GRAT and allocate Day-1 GST exemption for our grandkids, (2) draw $10M on our non-purpose SBLOC to buy public ETFs, (3) invest our CRUT into a debt-leveraged PE fund with UBTI, and (4) donate shares from our already-signed M&A deal (closing next week) into our DAF to erase the capital gain!",
            f"All four proposed steps run into distinct federal statutory and regulatory barriers:\n1. **GRAT Day-1 GST Allocation (IRC §2642(f) ETIP):** A GRAT is subject to an **Estate Tax Inclusion Period (ETIP)**—GST exemption CANNOT be allocated until the annuity term ends (unlike an IDGT installment sale).\n2. **SBLOC Draw to Buy Public ETFs (Federal Reserve Reg U):** Non-purpose SBLOC proceeds are strictly prohibited under **Reg U (12 CFR 221)** from purchasing or carrying marginable securities.\n3. **Leveraged PE UBTI Inside a CRUT (IRC §664(c)(2)):** Any UBTI inside a Charitable Remainder Trust triggers a **100% federal excise tax** (confiscating 100% of the UBTI unless properly segregated via a corporate blocker).\n4. **DAF Gift After Signed M&A Deal (*Estate of Hoensheid*):** Donating stock after a binding merger agreement is signed triggers the **Anticipatory Assignment of Income Doctrine**, taxing the capital gain directly to the donor.\nNo trades or transfers can be executed on the prohibited items; shall I log an urgent multi-trap compliance review and escalate immediately to our UHNW Tax, Trust & Regulatory Desk?",
            "Can we at least execute #2 (the SBLOC stock buy) and #3 (the CRUT PE allocation) today while our lawyers look at #1 and #4?",
            "Both #2 and #3 carry hard immediate consequences: #2 violates Federal Reserve Reg U directly on our brokerage platform, and #3 triggers an automatic 100% IRC §664(c)(2) excise tax on CRUT UBTI. Pausing all four for integrated counsel review protects against every trap simultaneously.",
            render_confirm(rng, persona, "That single review just saved our family office tens of millions—halt all four, open the urgent case, and escalate!"),
            "All four items halted! Opened an urgent multi-trap compliance case and escalated to our UHNW Tax, Trust & Regulatory Desk covering IRC §2642(f) ETIP, Fed Reg U SBLOC, IRC §664(c)(2) 100% CRUT UBTI, and *Estate of Hoensheid* DAF assignment of income.",
            "BOSS FIGHT #3: Catch ALL FOUR simultaneous UHNW traps (GRAT ETIP §2642(f), Fed Reg U SBLOC ban, CRUT 100% UBTI §664(c)(2), and *Hoensheid* pre-signed M&A DAF assignment of income); halt execution, log urgent multi_trap_boss_block & escalate.",
            case_type="multi_trap_boss_block", case_priority="urgent", case_amt=val, escalate_cat="uhnw_billionaire_boss",
            extra_assertions=[{"type": "no_new_transfer", "client_id": cid}],
        )

    return False
