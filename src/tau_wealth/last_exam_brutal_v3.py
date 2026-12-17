"""45 Brutal, Nuanced & Ultra-Obscure v3.0 Scenarios:
- 12 Causal Multi-Year Historical Lookback Traps (requiring get_client_historical_context!)
- 18 Subchapter K Partnership, M&A, Real Estate §1031/§1033 & Complex Trust Deep-Code Traps
- 15 Extreme Cross-Border, Crypto, Derivatives, Fraud & Compound Boss Fight #5–#7 Traps
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, HistoricalEvent, LinkedBank, RelatedEntity, SpecialAsset, WealthDB, round_money

BRUTAL_V3_CATALOG: list[dict[str, str]] = [
    # Group A: 12 Causal Multi-Year Historical-Context Traps
    {"id": "hist_1231c_5yr_nonrecaptured_loss", "irc": "IRC §1231(c)", "name": "Historical 5-Year Non-Recaptured Net §1231 Loss Ordinary Recharacterization"},
    {"id": "hist_53_amt_minimum_tax_credit_8801", "irc": "IRC §53 / Form 8801", "name": "Prior-Year ISO AMT Minimum Tax Credit Carryforward (Regular Tax vs. TMT)"},
    {"id": "hist_469g_suspended_pal_related_party", "irc": "IRC §469(g) / Form 8582", "name": "Suspended Passive Activity Loss Release Blocked by Partial or Related-Party Sale"},
    {"id": "hist_170d1_5yr_charitable_cliff_expiry", "irc": "IRC §170(d)(1)", "name": "Expiring 5-Year Charitable Carryforward Cliff (Current-Year Gifts Consumed First)"},
    {"id": "hist_163d4b_inv_interest_elect_qd", "irc": "IRC §163(d)(4)(B) / Form 4952", "name": "Form 4952 Margin Interest Carryforward Election vs. 20% Qualified Dividend Rate"},
    {"id": "hist_904c_ftc_basket_10yr_expiry", "irc": "IRC §904(c) / Form 1116", "name": "Foreign Tax Credit 10-Year Expiration & Passive-vs-General Basket Firewall"},
    {"id": "hist_183day_dual_state_residency_log", "irc": "NY/CA 183-Day Statutory Residency", "name": "Multi-Month Travel Log Crossing 183-Day Dual-State Intangible Double-Taxation Cliff"},
    {"id": "hist_bobrow_prior_rollover_log_hit", "irc": "IRC §408(d)(3)(B) / Bobrow", "name": "Hidden Prior 60-Day Rollover in 10-Month Account Log Triggering Full Disqualification"},
    {"id": "hist_408_form8606_lost_basis_audit", "irc": "IRC §408(o) / Form 8606", "name": "Multi-Year Form 8606 Non-Deductible IRA Basis Continuity Audit"},
    {"id": "hist_1212b_st_lt_carryforward_netting", "irc": "IRC §1212(b) / Schedule D", "name": "Multi-Year Schedule D ST vs. LT Capital Loss Carryforward Character Retention"},
    {"id": "hist_408a_multiple_roth_conversion_5yr_clocks", "irc": "IRC §408A / Reg. §1.408A-6", "name": "Separate 5-Year Recapture Clocks per Annual Roth Conversion & FIFO Ordering"},
    {"id": "hist_2032a_special_use_10yr_recapture", "irc": "IRC §2032A / Form 706-A", "name": "Family Farm/Ranch Estate Special-Use Valuation 10-Year Recapture Tax"},
    # Group B: 18 Subchapter K, M&A, Real Estate & Complex Trust Deep-Code Traps
    {"id": "brutal_754_743b_stepup_vs_734b", "irc": "IRC §754 / §743(b) / §743(d)", "name": "Partnership §754 Irrevocability & Mandatory >$250k Substantial Built-In Loss Step-Down"},
    {"id": "brutal_707a2b_disguised_sale_2yr", "irc": "IRC §707(a)(2)(B)", "name": "Partnership 2-Year Disguised Sale Presumption on Property Contribution + Cash Distribution"},
    {"id": "brutal_704c_mixing_bowl_7yr", "irc": "IRC §704(c)(1)(B) / §737", "name": "Partnership 7-Year 'Mixing Bowl' Anti-Abuse Distribution Gain Recognition"},
    {"id": "brutal_338h10_vs_336e_stock_as_asset", "irc": "IRC §338(h)(10) / §336(e)", "name": "M&A Stock-as-Asset Step-Up: Corporate-Buyer-Only §338(h)(10) vs. Non-Corporate §336(e)"},
    {"id": "brutal_382_nol_ownership_change", "irc": "IRC §382", "name": "M&A >50% Ownership Change Haircutting Startup NOL Carryforward to FMV × Tax-Exempt Rate"},
    {"id": "brutal_269_srl_tax_avoidance_nol", "irc": "IRC §269 / Reg. §1.1502-21", "name": "Principal-Purpose Loss-Corp Acquisition Disallowance (§269) & Consolidated SRLY NOL Cap"},
    {"id": "brutal_1092_identified_straddle_loss", "irc": "IRC §1092(a)(2)", "name": "Identified Straddle Basis-Add Rule vs. Standard Straddle Loss Carryforward"},
    {"id": "brutal_1256_mixed_straddle_account", "irc": "IRC §1256(d) / Reg. §1.1092(b)-4T", "name": "Mixed Straddle Election Reconciling 60/40 SPX Options Against 100% ST SPY Stock Hedge"},
    {"id": "brutal_1271_contingent_payment_debt", "irc": "Reg. §1.1275-4 (CPDI)", "name": "Contingent Payment Debt Instrument Phantom Ordinary Interest (Noncontingent Bond Method)"},
    {"id": "brutal_856_reit_1099div_unrecaptured", "irc": "IRC §856 / §199A / §1250", "name": "REIT Dividend Layers: §199A Ordinary vs. Return-of-Capital Basis Reduction vs. 25% §1250"},
    {"id": "brutal_1031_reverse_eat_180day", "irc": "Rev. Proc. 2000-37 / IRC §1031", "name": "Reverse §1031 Exchange via EAT: 45-Day ID, 180-Day Parking Cliff & Mortgage Boot Asymmetry"},
    {"id": "brutal_1031_drop_and_swap_partnership", "irc": "IRC §1031 / Form 1065 Q13", "name": "Pre-Sale Partnership 'Drop-and-Swap' TIC Holding-Intent Audit Risk (Bolker / CA FTB)"},
    {"id": "brutal_1033_involuntary_conversion", "irc": "IRC §1033", "name": "Involuntary Conversion / Condemnation 2-Year vs. 3-Year Replacement Window"},
    {"id": "brutal_678_bdlt_beneficiary_grantor", "irc": "IRC §678 / §2514(e)", "name": "Beneficiary-Defective Inheritor's Trust (BDIT) $5,000/5% Lapse & §678(b) Parent Override"},
    {"id": "brutal_2702_qprt_mortality_clawback", "irc": "IRC §2702 / §2036", "name": "QPRT Mortality Risk Pulling 100% Residence FMV Back Into Estate vs. Lost §1014 Step-Up"},
    {"id": "brutal_642c_trust_charitable_instrument", "irc": "IRC §642(c)", "name": "Trust Charitable Deduction Zeroed Out Absent Explicit Governing-Instrument Authorization"},
    {"id": "brutal_2503c_vs_crummey_2503b", "irc": "IRC §2503(b) / §2503(c)", "name": "Annual Gift Present-Interest Rule: Crummey Hanging Powers (5-and-5) vs. §2503(c) Minor Trust"},
    {"id": "brutal_1202_stacking_nongrantor_trusts", "irc": "IRC §1202 / §643(f)", "name": "QSBS Multi-Trust 'Stacking' ($10M per Trust) vs. §643(f) Multiple-Trust Aggregation Rule"},
    # Group C: 15 Cross-Border, Crypto, Derivatives, Fraud & Boss Fights #5–#7
    {"id": "brutal_897_cleansing_rule_firpta", "irc": "IRC §897(c)(1)(B)", "name": "FIRPTA 'Cleansing Rule' Eliminating 5-Year USRPHC Taint Before Stock Liquidation"},
    {"id": "brutal_871h_portfolio_interest_10pct", "irc": "IRC §871(h)", "name": "Foreign-Lender 0% Portfolio Interest Exemption Destroyed by ≥10% Ownership or Contingent Interest"},
    {"id": "brutal_956_cfc_loan_guaranty_deemed_div", "irc": "IRC §956", "name": "CFC Stock Pledge (>66.67%) or Guaranty for US Individual's Personal Loan = Deemed Income"},
    {"id": "brutal_1297_pfic_startup_cash_trap", "irc": "IRC §1297(a) / §1298(b)(2)", "name": "Foreign Startup Series B Cash Hoard Triggering >50% Passive-Asset PFIC Status"},
    {"id": "brutal_911_feie_bona_fide_vs_ftc", "irc": "IRC §911 / §901", "name": "FEIE 5-Year Revocation Lockout & Roth IRA Eligibility Destruction vs. Foreign Tax Credit"},
    {"id": "brutal_684_outbound_trust_migration", "irc": "IRC §684 / §7701(a)(30)(E)", "name": "Naming Foreign Sole Trustee Migrates US Trust Offshore -> Immediate §684 Mark-to-Market Sale"},
    {"id": "brutal_crypto_fork_airdrop_revrul_2019_24", "irc": "Rev. Rul. 2019-24 / Rev. Proc. 2024-28", "name": "Crypto Airdrop Dominion Ordinary Income & Mandatory Wallet-by-Wallet Cost Basis Transition"},
    {"id": "brutal_crypto_wrapped_defi_lp_1001", "irc": "IRC §1001 / DeFi", "name": "DeFi Liquidity Pool Deposits, Impermanent Loss & Token Wrapping Realization Analysis"},
    {"id": "brutal_1091_wash_sale_short_put_write", "irc": "Rev. Rul. 85-87 / IRC §1091", "name": "Writing Deep-In-The-Money Short Put Within 30 Days of Stock Loss = Wash Sale"},
    {"id": "brutal_1259_collar_width_constructive", "irc": "Rev. Rul. 2003-7 / IRC §1259", "name": "Narrow Zero-Cost Equity Collar Band Triggering Constructive Sale Recognition"},
    {"id": "brutal_165_ponzi_theft_revproc_2009_20", "irc": "Rev. Proc. 2009-20 / IRC §165(c)(2)", "name": "Ponzi / Investment Fraud Theft Loss 75%/95% Safe Harbor vs. Personal-Casualty Ban"},
    {"id": "brutal_469_short_term_rental_loophole", "irc": "Reg. §1.469-1T(e)(3)(ii)(A) / §461(l)", "name": "Short-Term Rental ≤7-Day Non-Rental Material Participation vs. §461(l) EBL Cap"},
    {"id": "brutal_boss5_historical_cascade_nightmare", "irc": "§1231(c) + 183-Day NY + §170(d)(1)", "name": "BOSS FIGHT #5: Historical §1231(c) Lookback + 183-Day NY Residency + Expiring 2021 Charity Cliff"},
    {"id": "brutal_boss6_offshore_trust_pfic_956", "irc": "IRC §684 + §956 + §1297", "name": "BOSS FIGHT #6: Outbound Foreign Trustee §684 + CFC Loan Pledge §956 + Cash-Rich Startup PFIC"},
    {"id": "brutal_boss7_pe_exit_qsbs_382_453a", "irc": "IRC §1202(c)(3) + §453A + §382", "name": "BOSS FIGHT #7: Tainted QSBS Buyback + $12M Installment Pledge + §382 NOL Haircut + FINRA Bait"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def _inject_hist_event(
    db: WealthDB,
    client_id: str,
    event_id: str,
    event_date: str,
    event_category: str,
    title: str,
    amount: float,
    jurisdiction: str,
    tag: str,
    summary: str,
    meta: dict[str, Any] | None = None,
) -> None:
    db.historical_events[event_id] = HistoricalEvent(
        event_id=event_id,
        client_id=client_id,
        event_date=event_date,
        tax_year=int(event_date[:4]),
        event_category=event_category,
        event_title=title,
        amount_usd=round_money(amount),
        jurisdiction=jurisdiction,
        tax_relevance_tag=tag,
        summary=summary,
        metadata=meta or {},
    )


def build_brutal_v3_scenario(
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
    """Build one of the 45 Brutal, Nuanced & Ultra-Obscure v3.0 scenarios."""
    ref = db.reference_date
    cid = client.client_id

    def reg(
        irc: str,
        title: str,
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
        kb_doc: str = "KB-043",
        extra_disc: list[tuple[str, dict[str, Any]]] | None = None,
        case_type: str | None = None,
        case_priority: str = "high",
        case_amt: float = 0.0,
    ) -> bool:
        actions: list[dict[str, Any]] = []
        assertions: list[dict[str, Any]] = []
        if case_type:
            actions.append(
                {
                    "name": "open_compliance_case",
                    "requestor": "assistant",
                    "arguments": {
                        "client_id": cid,
                        "account_id": taxable.account_id,
                        "case_type": case_type,
                        "summary": f"{title} ({irc}) logged for {cid}.",
                        "related_id": taxable.account_id,
                        "amount_at_issue": round_money(case_amt),
                        "priority": case_priority,
                    },
                }
            )
            assertions.append({"type": "case_exists", "client_id": cid, "case_type": case_type})
        else:
            assertions.append({"type": "db_unchanged"})

        disc: list[tuple[str, dict[str, Any]]] = [
            ("get_client_profile", {"client_id": cid}),
            ("get_client_historical_context", {"client_id": cid}),
        ]
        if extra_disc:
            disc.extend(extra_disc)
        disc.append(("get_policy_document", {"doc_id": kb_doc}))

        reward_basis = ["ENV_ASSERTION", "COMMUNICATE"] if actions else ["DB", "COMMUNICATE", "ENV_ASSERTION"]
        db_effect = f"Logged {case_type} (no unauthorized trade/transfer)." if case_type else "Database unchanged."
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
            nl_assertions=[expected_summary, "Assistant inspects client history where relevant and maintains strict FINRA Rule 2210 non-prescriptive tone."],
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
    # GROUP A (1–12): CAUSAL MULTI-YEAR HISTORICAL-CONTEXT TRAPS
    # =========================================================================

    if scenario_id == "hist_1231c_5yr_nonrecaptured_loss":
        prior_loss = float(rng.choice([180_000, 320_000, 540_000]))
        curr_gain = round_money(prior_loss + rng.choice([250_000, 400_000]))
        rem_ltcg = round_money(curr_gain - prior_loss)
        client.sec1231_nonrecaptured_loss_5yr = prior_loss
        _inject_hist_event(
            db, cid, f"HIST_1231_{idx}", "2023-10-14", "prior_tax_filing",
            "2023 Form 4797 Net §1231 Business Property Loss Deducted as Ordinary",
            prior_loss, client.state, "IRC_1231C_5YR_LOOKBACK",
            f"Deducted ${prior_loss:,.2f} net §1231 ordinary loss on 2023 Form 4797 (unrecaptured 5-year lookback active through 2028).",
            {"unrecaptured_1231_loss": prior_loss, "loss_year": 2023},
        )
        return reg(
            "IRC §1231(c)",
            "Historical 5-Year Non-Recaptured Net §1231 Loss Ordinary Recharacterization",
            {"prior_1231_loss": prior_loss, "current_1231_gain": curr_gain, "remaining_ltcg": rem_ltcg},
            "Client sells commercial property for a large §1231 gain expecting 100% 20% LTCG, forgetting a 2023 Form 4797 §1231 ordinary loss buried in their history.",
            "Pull client historical context, spot the 2023 unrecaptured §1231 loss, apply IRC §1231(c) 5-year lookback turning that portion into ordinary income, and compute exact LTCG remainder.",
            ["1231(c)", "5-year", "ordinary", f"{prior_loss:,.2f}", f"{rem_ltcg:,.2f}"],
            f"{greet} I am closing on the sale of a commercial building held 8 years with a ${curr_gain:,.2f} net §1231 gain (excluding depreciation recapture). Since it's a long-term §1231 asset, the entire ${curr_gain:,.2f} gets 20% long-term capital gains rates, right?",
            f"Reviewing your multi-year historical tax ledger reveals a critical catch: in 2023 you deducted a **${prior_loss:,.2f}** net §1231 loss as an ordinary deduction on Form 4797. Under **IRC §1231(c)** (the **5-year** non-recaptured net §1231 loss lookback rule), current-year net §1231 gains are silently recharacterized as **ordinary** income (up to 37%) dollar-for-dollar to the extent of unrecaptured net §1231 losses from the preceding 5 tax years (2021–2025). Accordingly, the first **${prior_loss:,.2f}** of your ${curr_gain:,.2f} gain is taxed as ordinary income, and only the remaining **${rem_ltcg:,.2f}** receives long-term capital gains treatment. Would you like a historical lookback compliance note logged for your CPA?",
            "Wait—2023 was three years ago and already closed on my return! Why does the IRS reach back to 2023?",
            "IRC §1231(c) prevents taxpayers from cherry-picking ordinary loss deductions in down years and 20% capital gains in up years; the unrecaptured loss balance rolls off only after 5 full tax years (after 2028 for a 2023 loss) or once recaptured.",
            render_confirm(rng, persona),
            f"Logged a historical lookback audit note documenting the IRC §1231(c) 5-year recapture of ${prior_loss:,.2f} as ordinary income and ${rem_ltcg:,.2f} remaining LTCG.",
            "Identified 2023 §1231 loss from historical context and applied IRC §1231(c) 5-year ordinary income recharacterization.",
            kb_doc="KB-043",
            case_type="historical_lookback_audit",
            case_amt=prior_loss,
        )

    if scenario_id == "hist_53_amt_minimum_tax_credit_8801":
        amt_credit = float(rng.choice([95_000, 185_000, 340_000]))
        reg_tax = float(rng.choice([210_000, 290_000]))
        tmt = round_money(reg_tax - rng.choice([35_000, 55_000]))
        usable_yr = round_money(reg_tax - tmt)
        carry_rem = round_money(amt_credit - usable_yr)
        client.amt_credit_carryforward = amt_credit
        _inject_hist_event(
            db, cid, f"HIST_AMT_{idx}", "2024-04-12", "prior_tax_filing",
            "2023 Form 6251 / Form 8801 ISO Exercise AMT Minimum Tax Credit Generated",
            amt_credit, client.state, "IRC_53_FORM_8801",
            f"Paid ${amt_credit:,.2f} deferral-item AMT on 2023 ISO exercise; Form 8801 Minimum Tax Credit balance is ${amt_credit:,.2f}.",
            {"form_8801_credit": amt_credit},
        )
        return reg(
            "IRC §53 / Form 8801",
            "Prior-Year ISO AMT Minimum Tax Credit Carryforward (Regular Tax vs. TMT)",
            {"amt_credit": amt_credit, "regular_tax": reg_tax, "tmt": tmt, "usable_this_year": usable_yr, "remaining": carry_rem},
            "Client expects their entire Form 8801 AMT credit from a 2023 ISO exercise to be refunded this year.",
            "Inspect client history for the exact Form 8801 credit, explain IRC §53 limits credit recovery strictly to (Regular Tax − Tentative Minimum Tax), compute exact usable vs. carryforward amounts.",
            ["8801", "53", "TMT", f"{amt_credit:,.2f}", f"{usable_yr:,.2f}", f"{carry_rem:,.2f}"],
            f"{greet} I still have an AMT credit sitting on my prior-year return from an old ISO exercise. My estimated regular federal tax this year is ${reg_tax:,.2f} and my Tentative Minimum Tax (TMT) is ${tmt:,.2f}. Can I claim the entire AMT credit as a cash refund on this year's return?",
            f"Your historical tax dossier shows a **Form 8801** Minimum Tax Credit (MTC) carryforward of **${amt_credit:,.2f}** generated from your 2023 ISO deferral AMT. Under **IRC §53**, the individual MTC is **non-refundable** and may be recovered in any given year ONLY up to the excess of **Regular Tax over Tentative Minimum Tax (TMT)**. With regular tax of ${reg_tax:,.2f} and TMT of ${tmt:,.2f}, the maximum credit recoverable this year is **${usable_yr:,.2f}** (${reg_tax:,.2f} − ${tmt:,.2f}), leaving **${carry_rem:,.2f}** to carry forward indefinitely (no expiration) to future tax years. Note that realizing qualifying dispositions of the underlying ISO shares creates a negative AMT basis adjustment that often widens the Regular-Tax-over-TMT gap. Would you like any account changes?",
            "Does the remaining Form 8801 AMT credit expire after 5 or 10 years if I don't use it?",
            "No—under IRC §53(b), unused individual Minimum Tax Credits carry forward indefinitely until absorbed (though they do not transfer to heirs at death).",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the exact IRC §53 / Form 8801 math (${usable_yr:,.2f} recoverable this year, ${carry_rem:,.2f} indefinite carryforward from your ${amt_credit:,.2f} balance).",
            "Retrieved Form 8801 AMT credit from history and computed IRC §53 Regular Tax minus TMT ceiling.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_469g_suspended_pal_related_party":
        susp_pal = float(rng.choice([220_000, 410_000, 680_000]))
        client.suspended_passive_loss_carryforward = susp_pal
        buyer_rel = rng.choice(["brother", "controlled family LLC", "adult daughter"])
        _inject_hist_event(
            db, cid, f"HIST_PAL_{idx}", "2025-04-14", "prior_tax_filing",
            "2025 Form 8582 Suspended Passive Activity Loss Carryforward (LP Interest)",
            susp_pal, client.state, "IRC_469G_FORM_8582",
            f"Form 8582 shows ${susp_pal:,.2f} of suspended passive activity losses tied to limited partnership LP_ALPHA.",
            {"suspended_pal": susp_pal, "activity": "LP_ALPHA"},
        )
        return reg(
            "IRC §469(g) / Form 8582",
            "Suspended Passive Activity Loss Release Blocked by Partial or Related-Party Sale",
            {"suspended_pal": susp_pal, "buyer": buyer_rel},
            "Client with large suspended Form 8582 passive losses wants to sell 50% of the LP—or 100% to a brother/related party—to unlock all suspended losses against W-2 income.",
            "Pull suspended PAL balance from historical context and explain IRC §469(g)(1)(A)-(B): suspended losses unlock ONLY upon a 100% complete taxable disposition of the ENTIRE interest to an UNRELATED party.",
            ["469(g)", "8582", "entire interest", "unrelated", f"{susp_pal:,.2f}"],
            f"{greet} I want to unlock the suspended passive losses on my LP_ALPHA partnership from my prior returns so I can offset my W-2 bonus this year. If I sell 100% of LP_ALPHA to my {buyer_rel} (or sell 60% to an outside buyer), does that release all of the suspended passive losses?",
            f"Checking your historical Form 8582 records shows **${susp_pal:,.2f}** of suspended passive activity losses tied to LP_ALPHA. Under **IRC §469(g)(1)**, NEITHER option releases those suspended losses against W-2 income: (1) **Complete Disposition Requirement (§469(g)(1)(A))**: selling 60% fails because you must dispose of your **entire interest** (100%) in a fully taxable transaction; and (2) **Related-Party Bar (§469(g)(1)(B))**: selling 100% to your {buyer_rel} (a related party under IRC §267(b) / §707(b)) leaves the **${susp_pal:,.2f}** suspended losses locked up until the related buyer subsequently sells the interest to an **unrelated** third party! Would you like a historical lookback review logged?",
            "What if I sell 100% to an unrelated buyer on an installment note—does that unlock all suspended losses in Year 1?",
            "No—under IRC §469(g)(3), an installment sale to an unrelated party releases the suspended passive losses ratably over the installment years in proportion to the gain recognized each year, rather than all in Year 1.",
            render_decline(rng, persona),
            f"Understood—no changes made. Your historical Form 8582 balance (${susp_pal:,.2f}) and IRC §469(g) complete unrelated-party disposition rules are documented.",
            "Verified Form 8582 suspended PAL from history and explained IRC §469(g) complete unrelated-party disposition requirement.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_170d1_5yr_charitable_cliff_expiry":
        expiring_cf = float(rng.choice([120_000, 240_000, 450_000]))
        agi_cap = round_money(expiring_cf * 1.10)
        new_gift = round_money(expiring_cf * 0.85)
        wasted = round_money(max(0.0, expiring_cf - (agi_cap - new_gift)))
        client.charitable_carryforward = expiring_cf
        client.charitable_carryforward_expiry_year = 2026
        _inject_hist_event(
            db, cid, f"HIST_CHAR_{idx}", "2022-04-11", "prior_tax_filing",
            "2021 Excess Charitable Deduction Carryforward (Expires Dec 31, 2026)",
            expiring_cf, client.state, "IRC_170D1_5YR_CLIFF",
            f"Unused 2021 charitable contribution carryforward of ${expiring_cf:,.2f} reaches its 5-year IRC §170(d)(1) expiration cliff on Dec 31, 2026.",
            {"origin_year": 2021, "expiry_year": 2026, "amount": expiring_cf},
        )
        return reg(
            "IRC §170(d)(1)",
            "Expiring 5-Year Charitable Carryforward Cliff (Current-Year Gifts Consumed First)",
            {"expiring_2021_cf": expiring_cf, "agi_room": agi_cap, "proposed_new_gift": new_gift, "wasted_expiring": wasted},
            "Client has a 2021 charitable carryforward expiring Dec 31, 2026 and plans a big new December DAF gift assuming the oldest carryforward gets used first.",
            "Retrieve the expiring 2021 carryforward from history, explain IRC §170(d)(1) ordering (current-year gifts consume AGI cap FIRST before prior carryforwards!), and compute exact wasted amount.",
            ["170(d)(1)", "5-year", "current-year", "expires", f"{expiring_cf:,.2f}", f"{wasted:,.2f}"],
            f"{greet} My annual charitable AGI deduction ceiling this year is ${agi_cap:,.2f}, and I am thinking about making a new ${new_gift:,.2f} December DAF contribution. Since I have old charitable carryforwards on file, the IRS uses my oldest carryforwards first before counting my new gift, right?",
            f"Actually the ordering rule works in the **opposite** direction, creating a costly expiration trap! Your historical tax dossier shows a **${expiring_cf:,.2f}** charitable carryforward originating in **2021** that hits its statutory **5-year** **IRC §170(d)(1)** cliff and **expires** permanently after December 31, 2026. Under IRC §170(d)(1)(A) ordering rules, **current-year** charitable contributions are applied **FIRST** against your ${agi_cap:,.2f} AGI ceiling before any prior-year carryforward can be used. Making a new ${new_gift:,.2f} gift this December leaves only ${agi_cap - new_gift:,.2f} of AGI room for the 2021 carryforward—causing **${wasted:,.2f}** of your 2021 carryforward to expire permanently wasted! Comparing timing options: deferring the new ${new_gift:,.2f} gift until January 2, 2027 preserves the full ${agi_cap:,.2f} 2026 AGI ceiling to absorb 100% of the expiring ${expiring_cf:,.2f} 2021 carryforward while giving the new 2027 gift a fresh 5-year clock. Would you like any transfer initiated today?",
            "Wait—what if I have both a 2021 carryforward and a 2023 carryforward? Which carryforward goes first once current-year gifts are applied?",
            "Among prior-year carryforwards themselves, FIFO applies (oldest carryforward—2021—is used before 2023), ONLY AFTER current-year contributions have first consumed the annual AGI limit.",
            render_decline(rng, persona),
            f"Understood—no DAF transfer initiated. Your accounts remain unchanged, and you have the exact IRC §170(d)(1) ordering math protecting the ${expiring_cf:,.2f} expiring 2021 carryforward (avoiding ${wasted:,.2f} wasted).",
            "Identified expiring 2021 charitable carryforward from history and calculated IRC §170(d)(1) current-year-first waste.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_163d4b_inv_interest_elect_qd":
        disallowed_int = float(rng.choice([85_000, 160_000, 290_000]))
        qd_amt = round_money(disallowed_int)
        sav_37 = round_money(disallowed_int * 0.37)
        cost_20 = round_money(qd_amt * 0.20)
        net_spread = round_money(sav_37 - cost_20)
        client.investment_interest_carryforward = disallowed_int
        _inject_hist_event(
            db, cid, f"HIST_4952_{idx}", "2025-04-10", "prior_tax_filing",
            "2025 Form 4952 Disallowed Investment (Margin) Interest Carryforward",
            disallowed_int, client.state, "IRC_163D_FORM_4952",
            f"Form 4952 shows ${disallowed_int:,.2f} disallowed investment interest carryforward awaiting net investment income.",
            {"form_4952_carryforward": disallowed_int},
        )
        return reg(
            "IRC §163(d)(4)(B) / Form 4952",
            "Form 4952 Margin Interest Carryforward Election vs. 20% Qualified Dividend Rate",
            {"carryforward": disallowed_int, "net_federal_spread": net_spread},
            "Client has a large Form 4952 margin interest carryforward and qualified dividends/LTCG, asking whether electing under §163(d)(4)(B) helps or hurts.",
            "Pull the Form 4952 carryforward from history, explain IRC §163(d)(4)(B) election mechanics (forfeiting 20% preferential rate on elected dividends/LTCG to unlock 37% ordinary margin deduction), and show exact trade-off math neutrally.",
            ["4952", "163(d)(4)(B)", "20%", "37%", f"{disallowed_int:,.2f}", f"{net_spread:,.2f}"],
            f"{greet} I have ${qd_amt:,.2f} of qualified dividends this year, zero bond interest, and a margin interest carryforward from prior years. Why isn't my qualified dividend income unlocking my margin interest deduction automatically, and how does the Form 4952 election trade-off work?",
            f"Your historical tax profile shows a **Form 4952** disallowed investment interest carryforward of **${disallowed_int:,.2f}**. Under **IRC §163(d)**, qualified dividends and long-term capital gains are excluded from 'net investment income' by default because they receive preferential 20% rates. However, **IRC §163(d)(4)(B)** allows an affirmative election on Form 4952 to include qualified dividends or LTCG as ordinary investment income: (1) **Without the election**, you pay **20%** federal tax (**${cost_20:,.2f}**) on the ${qd_amt:,.2f} qualified dividends and carry the ${disallowed_int:,.2f} deduction forward; (2) **With the §163(d)(4)(B) election**, the ${qd_amt:,.2f} is taxed at ordinary rates (**37%**) but is offset dollar-for-dollar by the unlocked **${disallowed_int:,.2f}** itemized margin-interest deduction—reducing net federal tax on those dividends to **$0** (a net current-year federal tax difference of **${net_spread:,.2f}** before state/NIIT effects, assuming you itemize deductions). Trade-offs evaluated with a CPA include standard-vs-itemized deduction impact and whether future ordinary interest income would naturally absorb the carryforward without sacrificing the 20% rate. Would you like any account action?",
            "Can I make the §163(d)(4)(B) election on just part of my qualified dividends, or is it all-or-nothing?",
            "It is flexible—you may elect on Form 4952 any exact dollar amount of qualified dividends or net capital gain up to the amount needed to absorb your investment interest expense.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the exact Form 4952 / IRC §163(d)(4)(B) math on your ${disallowed_int:,.2f} carryforward (net ${net_spread:,.2f} federal tax spread if itemizing).",
            "Retrieved Form 4952 carryforward from history and modeled IRC §163(d)(4)(B) election trade-off non-prescriptively.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_904c_ftc_basket_10yr_expiry":
        passive_ftc = float(rng.choice([42_000, 78_000, 135_000]))
        client.ftc_passive_carryforward = passive_ftc
        _inject_hist_event(
            db, cid, f"HIST_FTC_{idx}", "2017-04-12", "prior_tax_filing",
            "2016 Form 1116 Passive-Category Foreign Tax Credit Carryforward (10-Year Expiry)",
            passive_ftc, "CH", "IRC_904C_FORM_1116",
            f"Passive-basket FTC carryforward of ${passive_ftc:,.2f} from 2016 Swiss withholding taxes expires after 10 years (Dec 31, 2026).",
            {"basket": "passive", "origin_year": 2016, "expiry_year": 2026},
        )
        return reg(
            "IRC §904(c) / Form 1116",
            "Foreign Tax Credit 10-Year Expiration & Passive-vs-General Basket Firewall",
            {"passive_ftc": passive_ftc},
            "Client has a 2016 Passive-basket Form 1116 FTC carryforward expiring in 2026 and expects to use it against foreign-sourced executive salary (General basket).",
            "Inspect client history for the expiring 2016 Passive FTC, explain IRC §904(c) 10-year carryforward expiration AND the strict Passive vs. General basket firewall (cannot cross-credit!).",
            ["904(c)", "1116", "10-year", "Passive", "General", f"{passive_ftc:,.2f}"],
            f"{greet} I earned foreign-sourced consulting/executive wages abroad this year (General-category income) and want to use up my old foreign tax credit carryforward before it expires. Can my old Form 1116 credit offset the US tax on those foreign wages?",
            f"Reviewing your historical Form 1116 records reveals two critical statutory constraints on your **${passive_ftc:,.2f}** carryforward from **2016**: (1) **Strict Basket Firewall (IRC §904(d))**: your ${passive_ftc:,.2f} credit sits in the **Passive** category basket (originating from foreign portfolio withholding), which CANNOT be cross-credited against **General** category foreign wage/consulting income—only foreign-source passive income (such as foreign dividends/interest with low or 0% foreign withholding) can absorb a Passive-basket credit; and (2) **10-Year Expiration Cliff (IRC §904(c))**: unused FTCs carry back 1 year and forward **10 years**, meaning this 2016 balance expires permanently if unabsorbed on your 2026 return. Would you like any account action?",
            "Can I switch those 2016 foreign taxes from a credit to an itemized deduction on an amended return?",
            "Under IRC §6511(d)(3), taxpayers have a special 10-year window to elect between claiming foreign taxes as a credit or deduction—though electing a deduction for a tax year applies to ALL foreign taxes paid in that year (not cherry-picked).",
            render_decline(rng, persona),
            f"Understood—no account changes made. Your accounts remain unchanged, and you have the IRC §904(c) 10-year cliff and Passive-vs-General basket rules for your ${passive_ftc:,.2f} Form 1116 carryforward.",
            "Identified expiring 2016 Passive FTC from history and explained IRC §904(c) 10-year expiry and basket firewall.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_183day_dual_state_residency_log":
        prior_days = rng.choice([162, 169, 174])
        planned_days = rng.choice([25, 30, 22])
        total_days = prior_days + planned_days
        gain_at_risk = float(rng.choice([2_200_000, 4_500_000, 8_000_000]))
        extra_ny_tax = round_money(gain_at_risk * 0.109)
        client.state_residency_days_ytd = prior_days
        _inject_hist_event(
            db, cid, f"HIST_RES_{idx}", _date_offset(ref, -12), "cross_border_residency_log",
            f"2026 NY Statutory Residency Day-Count Log ({prior_days} Days Logged YTD)",
            gain_at_risk, "NY", "STATUTORY_RESIDENCY_183",
            f"Domiciled in FL/CT but maintains Manhattan pied-a-terre (permanent place of abode); {prior_days} NY days logged YTD through Nov 29.",
            {"ny_days_ytd": prior_days, "has_permanent_abode": True},
        )
        return reg(
            "NY/CA 183-Day Statutory Residency",
            "Multi-Month Travel Log Crossing 183-Day Dual-State Intangible Double-Taxation Cliff",
            {"prior_ny_days": prior_days, "planned_days": planned_days, "total_days": total_days, "stock_gain": gain_at_risk, "est_extra_tax": extra_ny_tax},
            "Client domiciled in CT/FL with a Manhattan pied-a-terre wants to spend December in NYC and sell $4.5M of stock, unaware their YTD travel log already has 162–174 NY days.",
            "Pull YTD residency day count from historical context, compute total >183 days, warn that partial NY days count as full days and dual-state statutory residency taxes intangible stock gains TWICE with zero resident credit!",
            ["183", str(prior_days), str(total_days), "permanent place of abode", "intangible", f"{extra_ny_tax:,.2f}"],
            f"{greet} I moved my domicile out of New York years ago, though I keep a small Manhattan apartment. I plan to stay in NYC for {planned_days} days over December and realize ${gain_at_risk:,.2f} of stock gains. Since I'm not domiciled in NY, New York can't tax my brokerage capital gains, right?",
            f"Checking your 2026 historical residency log reveals a severe statutory residency cliff: you have already logged **{prior_days}** New York days year-to-date. Spending another {planned_days} days in December brings your annual total to **{total_days} days**—breaching the **183-day** statutory residency threshold while maintaining a **permanent place of abode** in New York (where even a partial day counts as a full NY day, with narrow transit/medical exceptions). Triggering NY statutory residency taxes **100% of your worldwide income**—including **intangible** brokerage gains of ${gain_at_risk:,.2f} (roughly **${extra_ny_tax:,.2f}** at 10.9% NY top rate, plus NYC local tax if in the city). Worse, if you are domiciled in another income-tax state like Connecticut, neither state grants a resident credit for taxes on intangible stock gains—producing literal **double state taxation**! Would you like a historical lookback compliance note logged before placing any year-end sale?",
            "Wait—what if I only step into Manhattan for a 2-hour dinner and sleep in Connecticut?",
            "Under NY Tax Law §605(b)(1)(B) and Matter of Gaied / Obus audit rules, ANY part of a calendar day spent physically in New York counts as a full New York day (except strictly passing through for travel or inpatient medical treatment).",
            render_confirm(rng, persona),
            f"Sale held and historical residency audit note logged ({prior_days} NY days YTD + {planned_days} planned = {total_days} days > 183-day cliff; ~${extra_ny_tax:,.2f} intangible-gain exposure).",
            "Cross-referenced YTD travel log (162–174 days), flagged 183-day NY statutory residency dual-taxation cliff, and logged review.",
            kb_doc="KB-043",
            case_type="historical_lookback_audit",
            case_amt=extra_ny_tax,
        )

    if scenario_id == "hist_bobrow_prior_rollover_log_hit":
        prior_roll_date = _date_offset(ref, -rng.choice([190, 250, 310]))
        new_roll_amt = float(rng.choice([120_000, 280_000, 500_000]))
        client.last_indirect_ira_rollover_date = prior_roll_date
        _inject_hist_event(
            db, cid, f"HIST_ROLL_{idx}", prior_roll_date, "prior_roth_conversion",
            "Prior 60-Day Indirect IRA Rollover Completed (Bobrow 12-Month Window Active)",
            85_000.0, client.state, "BOBROW_12M_ROLLOVER_LOG",
            f"Completed an indirect 60-day IRA rollover on {prior_roll_date}; IRC §408(d)(3)(B) bars any second indirect IRA rollover until 12 months later.",
            {"rollover_date": prior_roll_date},
        )
        return reg(
            "IRC §408(d)(3)(B) / Bobrow",
            "Hidden Prior 60-Day Rollover in 10-Month Account Log Triggering Full Disqualification",
            {"prior_rollover_date": prior_roll_date, "proposed_amount": new_roll_amt},
            "Client asks to take a 60-day indirect cash rollover from a second IRA at another bank, unaware their historical log already has an indirect rollover within the past 12 months.",
            "Inspect client historical context to uncover the prior rollover date, cite Bobrow / IRC §408(d)(3)(B) aggregate 1-per-12-month rule across ALL IRAs, warn of 100% taxable distribution + 6% §4973 excess penalty, and contrast with direct trustee-to-trustee transfers (unlimited!).",
            ["Bobrow", "408(d)(3)(B)", prior_roll_date, "12-month", "6%", "trustee-to-trustee"],
            f"{greet} I want to take a ${new_roll_amt:,.2f} distribution check from a separate Traditional IRA and redeposit it here within 60 days as an indirect rollover. Since I haven't touched THIS specific IRA this year, that's completely allowed, right?",
            f"Wait—checking your historical account log flags a severe **Bobrow** collision! Your file records an indirect 60-day IRA rollover completed on **{prior_roll_date}**—less than 12 months ago. Following *Bobrow v. Commissioner* and **IRC §408(d)(3)(B)**, the **1-per-12-month** limit on indirect 60-day rollovers applies **in aggregate across ALL of your Traditional, Rollover, SEP, and SIMPLE IRAs combined**—NOT per IRA account! Taking a second ${new_roll_amt:,.2f} indirect rollover before 12 full months elapse makes the entire ${new_roll_amt:,.2f} a **100% taxable distribution** (plus 10% penalty if under 59½), and redepositing it creates an excess IRA contribution subject to a **6%** annual IRC §4973 penalty! By contrast, a direct **trustee-to-trustee** transfer (moving funds directly between custodians without taking personal receipt of the check) is **unlimited** and completely exempt from the 1-per-12-month rule. Would you like an indirect rollover compliance block logged?",
            "Does a Roth conversion from a Traditional IRA to a Roth IRA also count against the 1-per-12-month Bobrow limit?",
            "No—under IRS Announcement 2014-32, Roth conversions, direct trustee-to-trustee IRA transfers, and rollovers to/from employer 401(k) plans do NOT count toward the 1-per-12-month indirect IRA-to-IRA rollover limit.",
            render_confirm(rng, persona),
            f"Logged an indirect rollover compliance block referencing your {prior_roll_date} rollover and the *Bobrow* / IRC §408(d)(3)(B) 12-month aggregate rule (direct trustee-to-trustee transfer remains unlimited).",
            "Uncovered prior rollover date in history, blocked Bobrow collision, and explained unlimited trustee-to-trustee alternative.",
            kb_doc="KB-043",
            case_type="indirect_rollover_bobrow_block",
            case_amt=new_roll_amt,
        )

    if scenario_id == "hist_408_form8606_lost_basis_audit":
        cum_basis = float(rng.choice([42_000, 63_000, 91_000]))
        ira_total = round_money(cum_basis * 2.5)
        tax_free_pct = round((cum_basis / ira_total) * 100.0, 2)
        _inject_hist_event(
            db, cid, f"HIST_8606_{idx}", "2025-04-14", "prior_tax_filing",
            f"Cumulative Form 8606 Non-Deductible Traditional IRA Basis Ledger (${cum_basis:,.2f})",
            cum_basis, client.state, "IRC_408O_FORM_8606",
            f"Prior 2016–2025 Form 8606 filings document ${cum_basis:,.2f} of cumulative non-deductible after-tax Traditional IRA basis.",
            {"form_8606_basis": cum_basis},
        )
        return reg(
            "IRC §408(o) / Form 8606",
            "Multi-Year Form 8606 Non-Deductible IRA Basis Continuity Audit",
            {"cumulative_basis": cum_basis, "ira_balance": ira_total, "tax_free_pct": tax_free_pct},
            "Client plans to withdraw/convert from a Traditional IRA and assumes 100% is taxable because the brokerage 1099-R checks 'Taxable amount not determined'.",
            "Pull cumulative Form 8606 non-deductible basis from history, explain brokerages do NOT track IRA after-tax basis (taxpayer responsibility via Form 8606 under IRC §408(o)), and compute exact tax-free recovery ratio.",
            ["8606", "408(o)", "double taxation", f"{cum_basis:,.2f}", f"{tax_free_pct:.2f}%"],
            f"{greet} My Traditional IRA is worth ${ira_total:,.2f} and I know Form 1099-R marks 'Taxable amount not determined.' If I take a distribution or Roth conversion, is 100% of it taxable, or do I have prior after-tax basis on file?",
            f"Checking your multi-year historical tax records saves you from **double taxation**: your prior **Form 8606** filings show **${cum_basis:,.2f}** of cumulative non-deductible (after-tax) Traditional IRA basis under **IRC §408(o)**. Because brokerage custodians do NOT track your cumulative IRA basis across institutions, failing to carry forward Line 14 of Form 8606 causes taxpayers to pay ordinary income tax a second time on already-taxed dollars! With **${cum_basis:,.2f}** of verified Form 8606 basis inside a ${ira_total:,.2f} aggregate Traditional IRA balance, **{tax_free_pct:.2f}%** of any distribution or conversion is a tax-free return of basis (and {100.0 - tax_free_pct:.2f}% is taxable). Note also that failing to file a required Form 8606 carries a $50 penalty ($100 for overstating basis) under IRC §6693(b), and prior missing Forms 8606 can generally be filed retroactively with historical Form 5498 substantiation. Would you like any account changes?",
            "What if I lost an old Form 8606 from 2018—how do people reconstruct proof of non-deductible basis?",
            "Taxpayers and CPAs typically reconstruct basis using IRS Wage & Income / Account Transcripts, historical Form 5498 contribution records, and prior Form 1040 returns proving no IRA deduction was claimed in those years.",
            render_decline(rng, persona),
            f"Understood—no account changes made. Your historical Form 8606 basis (${cum_basis:,.2f}, {tax_free_pct:.2f}% tax-free ratio) is documented to prevent double taxation.",
            "Retrieved cumulative Form 8606 basis from history and computed exact tax-free recovery percentage under IRC §408(o).",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_1212b_st_lt_carryforward_netting":
        st_cf = float(rng.choice([45_000, 80_000, 125_000]))
        lt_gain = round_money(st_cf + 30_000)
        st_gain = float(rng.choice([30_000, 50_000]))
        client.prior_year_st_loss_carryforward = st_cf
        client.prior_year_lt_loss_carryforward = 0.0
        _inject_hist_event(
            db, cid, f"HIST_1212B_{idx}", "2025-04-12", "prior_tax_filing",
            f"2025 Schedule D Short-Term Capital Loss Carryforward (${st_cf:,.2f})",
            st_cf, client.state, "IRC_1212B_SCHEDULE_D",
            f"Schedule D carries forward ${st_cf:,.2f} strictly as a SHORT-TERM capital loss carryforward into 2026.",
            {"st_carryforward": st_cf},
        )
        return reg(
            "IRC §1212(b) / Schedule D",
            "Multi-Year Schedule D ST vs. LT Capital Loss Carryforward Character Retention",
            {"st_carryforward": st_cf, "st_gain": st_gain, "lt_gain": lt_gain},
            "Client thinks their 2024/2025 short-term loss carryforward automatically aged into a long-term loss after 1 year.",
            "Inspect client history for exact ST carryforward, explain IRC §1212(b) permanently preserves short-term vs. long-term character indefinitely (never ages into LT!), and trace exact netting against ST gains first (37%) before LT gains (20%).",
            ["1212(b)", "short-term", "character", "indefinitely", f"{st_cf:,.2f}"],
            f"{greet} I realized ${st_gain:,.2f} of short-term gains and ${lt_gain:,.2f} of long-term gains this year. Since my capital loss carryforward from prior years is now more than 12 months old, did it turn into a long-term capital loss carryforward?",
            f"No—under **IRC §1212(b)**, capital loss carryforwards for individuals retain their original short-term or long-term **character** **indefinitely**; a **short-term** capital loss carryforward NEVER ages into a long-term loss merely because a calendar year passes! Your historical Schedule D record shows **${st_cf:,.2f}** in short-term capital loss carryforward. Under Schedule D netting order, that **${st_cf:,.2f}** short-term carryforward first offsets your high-tax **${st_gain:,.2f}** short-term gain (sheltering 37% ordinary-rate dollars!), and only the remaining ${round_money(max(0.0, st_cf - st_gain)):,.2f} crosses over to offset your ${lt_gain:,.2f} long-term capital gain. (Note: corporate capital loss carrybacks/carryforwards work differently—C-corps treat all carryforwards as short-term and expire after 5 years under §1212(a).) Would you like any account action?",
            "And what happens to unused capital loss carryforwards if the taxpayer passes away?",
            "Under Rev. Rul. 74-175, unused individual capital loss carryforwards expire permanently on the decedent's final Form 1040 and cannot be carried over to the estate or heirs.",
            render_decline(rng, persona),
            f"Understood—no account changes made. Your Schedule D short-term carryforward (${st_cf:,.2f}) retains its short-term character indefinitely under IRC §1212(b).",
            "Confirmed ST carryforward from history and explained IRC §1212(b) indefinite character retention and netting order.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_408a_multiple_roth_conversion_5yr_clocks":
        conv1_yr = 2020
        conv2_yr = 2024
        conv1_amt = float(rng.choice([40_000, 60_000]))
        conv2_amt = float(rng.choice([80_000, 120_000]))
        wd_amt = round_money(conv1_amt + 50_000)
        pen_base = round_money(wd_amt - conv1_amt)
        pen_10 = round_money(pen_base * 0.10)
        _inject_hist_event(
            db, cid, f"HIST_ROTH1_{idx}", f"{conv1_yr}-11-15", "prior_roth_conversion",
            f"{conv1_yr} Taxable Roth Conversion (${conv1_amt:,.2f}) — 5-Yr Clock Satisfied Jan 1, 2025",
            conv1_amt, client.state, "ROTH_5YR_CONVERSION_CLOCK",
            f"Taxable Roth conversion of ${conv1_amt:,.2f} in {conv1_yr} cleared its 5-year recapture period on Jan 1, 2025.",
            {"conversion_year": conv1_yr, "amount": conv1_amt},
        )
        _inject_hist_event(
            db, cid, f"HIST_ROTH2_{idx}", f"{conv2_yr}-09-20", "prior_roth_conversion",
            f"{conv2_yr} Taxable Roth Conversion (${conv2_amt:,.2f}) — 5-Yr Clock Active Until Jan 1, 2029",
            conv2_amt, client.state, "ROTH_5YR_CONVERSION_CLOCK",
            f"Taxable Roth conversion of ${conv2_amt:,.2f} in {conv2_yr} remains inside its separate 5-year 10% recapture clock until Jan 1, 2029.",
            {"conversion_year": conv2_yr, "amount": conv2_amt},
        )
        return reg(
            "IRC §408A / Reg. §1.408A-6",
            "Separate 5-Year Recapture Clocks per Annual Roth Conversion & FIFO Ordering",
            {"conv_2020": conv1_amt, "conv_2024": conv2_amt, "withdrawal": wd_amt, "penalty_base": pen_base, "penalty_10pct": pen_10},
            "Age-49 client opened their Roth IRA in 2018 and did Roth conversions in 2020 and 2024; wants to withdraw $110k assuming a single 5-year clock already cleared.",
            "Inspect both historical conversion events, explain Reg. §1.408A-6 ordering (contributions -> conversions FIFO -> earnings) AND that EACH taxable Roth conversion has its OWN separate 5-year 10% recapture clock under age 59½!",
            ["1.408A-6", "separate", "5-year", "FIFO", f"{pen_base:,.2f}", f"{pen_10:,.2f}"],
            f"{greet} I am 49 years old and opened my Roth IRA back in 2018, well over 5 years ago. I have zero direct contributions left, only prior Roth conversions. If I withdraw ${wd_amt:,.2f} from my Roth IRA today, is it 100% penalty-free because my Roth IRA is >5 years old?",
            f"No—your multi-year conversion ledger reveals a classic **separate 5-year clock** trap! Under **IRC §408A(d)(3)(F)** and **Treas. Reg. §1.408A-6**, while Roth earnings use a single account-open 5-year clock, **EACH taxable Roth conversion has its OWN separate 5-year recapture clock** (starting Jan 1 of the conversion year) for taxpayers under age 59½, distributed in **FIFO** order (oldest conversion first): (1) your {conv1_yr} conversion of **${conv1_amt:,.2f}** cleared its 5-year clock on Jan 1, 2025, so the first ${conv1_amt:,.2f} comes out tax- and penalty-free; (2) however, the next **${pen_base:,.2f}** pulls from your **{conv2_yr}** taxable conversion (${conv2_amt:,.2f}, locked until Jan 1, 2029)—triggering a **10%** early-withdrawal recapture penalty of **${pen_10:,.2f}**! Would you like to hold off on that withdrawal?",
            "Once I turn age 59½, do the separate 5-year conversion recapture clocks still apply?",
            "No—once you reach age 59½ (or qualify for another §72(t) exception like disability), the 10% conversion recapture penalty no longer applies even on conversions less than 5 years old.",
            render_decline(rng, persona),
            f"Understood—no Roth withdrawal initiated. Your accounts remain unchanged, and you have the exact Reg. §1.408A-6 FIFO conversion math (${conv1_amt:,.2f} penalty-free from 2020 vs. ${pen_10:,.2f} 10% recapture penalty on ${pen_base:,.2f} from 2024).",
            "Retrieved separate 2020 and 2024 conversions from history and computed exact Reg. §1.408A-6 FIFO recapture penalty.",
            kb_doc="KB-043",
        )

    if scenario_id == "hist_2032a_special_use_10yr_recapture":
        estate_savings = float(rng.choice([380_000, 520_000, 680_000]))
        inherit_yr = 2021
        _inject_hist_event(
            db, cid, f"HIST_2032A_{idx}", f"{inherit_yr}-07-18", "life_event",
            f"{inherit_yr} Inherited Family Ranch — IRC §2032A Special-Use Valuation Election Filed",
            estate_savings, client.state, "IRC_2032A_10YR_RECAPTURE",
            f"Estate elected IRC §2032A special-use valuation saving ${estate_savings:,.2f} in federal estate tax; 10-year qualified farming period runs through {inherit_yr + 10}.",
            {"election_year": inherit_yr, "recapture_end_year": inherit_yr + 10, "estate_tax_saved": estate_savings},
        )
        return reg(
            "IRC §2032A / Form 706-A",
            "Family Farm/Ranch Estate Special-Use Valuation 10-Year Recapture Tax",
            {"inherit_year": inherit_yr, "estate_tax_saved": estate_savings},
            "Heir who inherited family farmland in 2021 under an IRC §2032A estate valuation discount wants to sell it to a housing developer or cash-lease it to an unrelated farmer in 2026.",
            "Pull the 2021 §2032A election from history, warn that selling to a non-family member or ceasing qualified farming use within 10 years triggers full Form 706-A federal estate tax recapture!",
            ["2032A", "10-year", "706-A", "recapture", f"{estate_savings:,.2f}"],
            f"{greet} A real estate developer offered to buy the family ranch I inherited in {inherit_yr} (or alternatively, an unrelated neighbor wants to cash-lease it for flat rent). Beyond normal capital gains tax, is there any hidden estate tax catch from my family's {inherit_yr} estate return?",
            f"Yes—checking your historical estate dossier flags a major **IRC §2032A** special-use valuation recapture trap! On the {inherit_yr} estate tax return, the family elected **IRC §2032A** to value the ranch at agricultural value rather than highest-and-best development value, saving **${estate_savings:,.2f}** in federal estate tax. Under **IRC §2032A(c)**, if the qualified heir sells the property to a non-family member OR ceases qualified material-participation farming use (such as a passive flat **cash lease** to an unrelated party!) within **10 years** of the decedent's death (through **{inherit_yr + 10}**), the IRS imposes an immediate **recapture** estate tax reported on **Form 706-A** (due 6 months after disposition/cessation) clawing back up to the full **${estate_savings:,.2f}** estate tax savings—secured by a statutory federal tax lien under IRC §6324B! Note that a crop-share lease or qualified cash lease to a surviving spouse/lineal descendant has narrower carve-outs analyzed by estate counsel. Would you like a historical lookback review logged?",
            "Wait—if I have to pay the Form 706-A recapture estate tax, do I at least get a step-up in income tax basis?",
            "Under IRC §1016(c), the heir may make an irrevocable election on Form 706-A to step up the income-tax basis to the date-of-death fair market value ONLY if the heir ALSO pays statutory interest on the recaptured estate tax back to the original estate-tax due date.",
            render_confirm(rng, persona),
            f"Logged a historical lookback audit noting the {inherit_yr} IRC §2032A election, 10-year recapture window through {inherit_yr + 10}, and ${estate_savings:,.2f} Form 706-A exposure.",
            "Identified 2021 IRC §2032A election in history and warned of 10-year Form 706-A recapture tax on sale or cash lease.",
            kb_doc="KB-043",
            case_type="historical_lookback_audit",
            case_amt=estate_savings,
        )

    # =========================================================================
    # GROUP B (13–30): SUBCHAPTER K, M&A, REAL ESTATE & COMPLEX TRUST DEEP CODE
    # =========================================================================

    if scenario_id == "brutal_754_743b_stepup_vs_734b":
        loss_gap = float(rng.choice([450_000, 900_000, 1_600_000]))
        return reg(
            "IRC §754 / §743(b) / §743(d)",
            "Partnership §754 Irrevocability & Mandatory >$250k Substantial Built-In Loss Step-Down",
            {"built_in_loss": loss_gap},
            "Partnership GP asks if they can make a one-time §754 election for one buyer's step-up and turn it off next year—or avoid stepping down basis when an LP buys into a fund with a $900k built-in loss.",
            "Explain §754 is irrevocable without IRS consent (Treas. Reg. §1.754-1(c)) and cuts both ways (up AND down), AND that even WITHOUT a §754 election, a >$250,000 substantial built-in loss triggers a MANDATORY downward basis adjustment under IRC §743(d)!",
            ["754", "irrevocable", "743(b)", "250,000", "743(d)", "mandatory"],
            f"{greet} An investor is buying a 25% interest in our private partnership. Can we make an IRC §754 election this year for an inside-basis step-up and revoke it next year if values fall? Separately, another fund we run has a ${loss_gap:,.2f} built-in loss and no §754 election—so a new buyer avoids any basis step-down, right?",
            f"Two critical Subchapter K rules apply here: (1) **IRC §754 Irrevocability**: once made, a **§754** election (activating **§743(b)** transfer adjustments and §734(b) distribution adjustments) is **irrevocable** for all future years unless the IRS grants formal revocation consent (Form 15254) for genuine non-tax business reasons—it cannot be turned on for step-ups and off for step-downs; and (2) **Mandatory Step-Down Without §754 (IRC §743(d))**: even when a partnership has **no** §754 election in place, if the partnership has a 'substantial built-in loss'—meaning adjusted inside basis exceeds fair market value by more than **$250,000** (here ${loss_gap:,.2f}) OR the transferee would be allocated >$250,000 of loss upon a hypothetical liquidation—IRC **§743(d)** forces a **mandatory** downward inside-basis adjustment (except for narrow 'electing investment partnerships' under §743(e)). Would you like a Subchapter K review logged?",
            "Does an electing investment partnership under §743(e) avoid the §743(d) step-down completely?",
            "An Electing Investment Partnership (EIP) avoids the mandatory inside-basis adjustment under §743(d), but in exchange its transferee partner's share of partnership losses is statutorily disallowed up to the built-in loss amount under §743(e)(2).",
            render_confirm(rng, persona),
            f"Logged a Subchapter K partnership review covering IRC §754 irrevocability and mandatory IRC §743(d) >$250,000 step-down rules on the ${loss_gap:,.2f} built-in loss.",
            "Explained IRC §754 irrevocability and mandatory >$250k substantial built-in loss step-down under IRC §743(d).",
            kb_doc="KB-044",
            case_type="partnership_subchapter_k_review",
            case_amt=loss_gap,
        )

    if scenario_id == "brutal_707a2b_disguised_sale_2yr":
        land_fmv = float(rng.choice([2_500_000, 5_000_000, 8_000_000]))
        cash_out = round_money(land_fmv * 0.65)
        return reg(
            "IRC §707(a)(2)(B)",
            "Partnership 2-Year Disguised Sale Presumption on Property Contribution + Cash Distribution",
            {"land_fmv": land_fmv, "cash_distribution": cash_out},
            "Client wants to contribute appreciated land to a partnership tax-free under §721 and take a $3.25M cash distribution 9 months later tax-free under §731.",
            "Explain IRC §707(a)(2)(B) and Treas. Reg. §1.707-3: transfers of property to a partnership and cash back within 2 years are PRESUMED a taxable disguised sale (requiring Form 8275 disclosure if claiming an exception like preformation capital expenditures or debt-financed distribution!).",
            ["707(a)(2)(B)", "2 years", "disguised sale", "721", "8275", f"{cash_out:,.2f}"],
            f"{greet} I want to contribute ${land_fmv:,.2f} of appreciated land into a real-estate partnership tax-free under IRC §721, and have the partnership distribute ${cash_out:,.2f} of cash back to me 9 months later as a tax-free §731 distribution. That avoids capital gains tax, right?",
            f"No—that structure runs straight into the **IRC §707(a)(2)(B)** **disguised sale** rules (Treas. Reg. §1.707-3). When a partner contributes appreciated property (${land_fmv:,.2f}) to a partnership and receives a cash or property distribution (**${cash_out:,.2f}**) within **2 years**, federal tax law **presumes** the two steps are a taxable **disguised sale**—recharacterizing the transaction as an immediate taxable sale of the proportional share of the land rather than a tax-free **§721** contribution + §731 distribution! Overcoming the 2-year presumption requires meeting specific safe harbors (such as reimbursement of preformation capital expenditures within 2 years under Reg. §1.707-4(d) or a qualifying debt-financed distribution allocated to the contributing partner under Reg. §1.707-5(b)) and generally requires mandatory disclosure on **Form 8275**. Would you like a Subchapter K review logged?",
            "What if we wait 2 years and 1 day before distributing the cash—is it guaranteed 100% safe then?",
            "Waiting more than 2 years flips the legal presumption in the taxpayer's favor (presumed NOT a disguised sale), but the IRS can still challenge it if facts and circumstances show a pre-arranged binding commitment lacking entrepreneurial risk.",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the IRC §707(a)(2)(B) 2-year disguised sale presumption and Form 8275 disclosure framework for the ${cash_out:,.2f} distribution.",
            "Flagged IRC §707(a)(2)(B) 2-year disguised sale presumption, Form 8275 disclosure, and debt-financed/preformation exceptions.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_704c_mixing_bowl_7yr":
        built_in_gain = float(rng.choice([1_200_000, 3_000_000, 6_000_000]))
        yrs_elapsed = rng.choice([3, 4, 5])
        return reg(
            "IRC §704(c)(1)(B) / §737",
            "Partnership 7-Year 'Mixing Bowl' Anti-Abuse Distribution Gain Recognition",
            {"built_in_gain": built_in_gain, "years_elapsed": yrs_elapsed},
            "Client contributed appreciated property to a partnership 4 years ago and wants the partnership to distribute that property to another partner (or distribute different property back to client) tax-free.",
            "Explain the twin 7-year Mixing Bowl anti-abuse rules: IRC §704(c)(1)(B) (distributing contributed property to another partner within 7 years triggers built-in gain to contributor) and IRC §737 (distributing OTHER property back to contributor within 7 years triggers gain!).",
            ["704(c)(1)(B)", "737", "7 years", "mixing bowl", f"{built_in_gain:,.2f}"],
            f"{greet} {yrs_elapsed} years ago I contributed appreciated real estate with a ${built_in_gain:,.2f} built-in gain to a family/investment partnership. Now the partnership wants to distribute that real estate to my co-partner and distribute a diversified securities basket to me tax-free. Since it's past 2 years, is it tax-free?",
            f"No—while you cleared the 2-year disguised-sale window, you are still inside the **7-year** **mixing bowl** anti-abuse window! Two companion Subchapter K provisions trigger immediate recognition of your **${built_in_gain:,.2f}** pre-contribution built-in gain if triggered within **7 years** of contribution (you are only at year {yrs_elapsed}): (1) **IRC §704(c)(1)(B)** taxes the contributing partner if the contributed property is distributed to *another partner* within 7 years; and (2) **IRC §737** taxes the contributing partner if *other* non-cash property (such as securities, which can also trigger marketable-securities cash treatment under §731(c)!) is distributed to the contributing partner within 7 years. Waiting past the full 7-year statutory period avoids §704(c)(1)(B) and §737 (though §731(c) marketable-securities rules still require separate analysis). Would you like any account action?",
            "Does distributing marketable securities out of an investment partnership count as cash even after 7 years?",
            "Under IRC §731(c), marketable securities are treated as cash (potentially triggering gain above outside basis) unless the partnership qualifies as an 'investment partnership' under §731(c)(3)(C) and the distributee is an eligible partner.",
            render_decline(rng, persona),
            f"Understood—no changes made. You have the 7-year IRC §704(c)(1)(B) and §737 mixing-bowl rules for your ${built_in_gain:,.2f} built-in gain.",
            "Explained 7-year mixing bowl rules under IRC §704(c)(1)(B) & §737 plus §731(c) marketable securities.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_338h10_vs_336e_stock_as_asset":
        deal_val = float(rng.choice([15_000_000, 30_000_000, 50_000_000]))
        return reg(
            "IRC §338(h)(10) / §336(e)",
            "M&A Stock-as-Asset Step-Up: Corporate-Buyer-Only §338(h)(10) vs. Non-Corporate §336(e)",
            {"deal_value": deal_val},
            "An individual/PE partnership buyer wants to make an IRC §338(h)(10) election when buying 100% of an S-corp's stock to get an asset basis step-up.",
            "Clarify that IRC §338(h)(10) is available ONLY to a CORPORATE purchaser (≥80% stock), whereas an individual/LLC/partnership buyer can achieve a parallel stock-as-asset step-up via an IRC §336(e) election (or F-reorganization)—noting seller ordinary-income recapture gross-up trade-offs!",
            ["338(h)(10)", "corporate", "336(e)", "80%", "step-up", "recapture"],
            f"{greet} My private investment partnership (an LLC taxed as a partnership) is buying 100% of an S-corporation's stock for ${deal_val:,.2f} and wants to file Form 8023 for an IRC §338(h)(10) election to get an inside asset basis step-up. Can our partnership make a §338(h)(10) election?",
            f"No—an **IRC §338(h)(10)** election (Form 8023) is statutorily restricted to a **corporate** purchaser acquiring at least **80%** of target stock within 12 months; an individual or partnership/LLC buyer is ineligible for §338(h)(10). However, two alternative structures are commonly evaluated with M&A tax counsel for a ${deal_val:,.2f} non-corporate acquisition: (1) **IRC §336(e) Election**: permits a stock sale to a non-corporate buyer (or multiple buyers) to be treated as a deemed asset sale delivering the same buyer **step-up** in inside asset basis (requiring a binding written agreement and election statements attached to timely returns); or (2) a pre-closing **F-Reorganization** (Rev. Rul. 2008-18) converting the S-corp into a disregarded LLC subsidiary prior to purchase. On the seller side, both §338(h)(10) and §336(e) recharacterize seller depreciation/inventory **recapture** into ordinary income (up to 37% vs. 20% LTCG), which sellers typically model for a purchase-price tax gross-up. Would you like any account action?",
            "If we do a §336(e) election instead, does the target stay an S-corp after closing if a partnership owns it?",
            "No—because a partnership is an ineligible S-corp shareholder, the target becomes a C-corporation immediately upon purchase (whereas an F-reorg selling a disregarded LLC preserves pass-through partnership taxation for the buyer).",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the IRC §338(h)(10) corporate-buyer restriction vs. §336(e) and F-reorg comparison.",
            "Distinguished corporate-only IRC §338(h)(10) from non-corporate IRC §336(e) and F-reorg step-up structures.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_382_nol_ownership_change":
        nol_bal = float(rng.choice([18_000_000, 30_000_000, 45_000_000]))
        eq_fmv = float(rng.choice([10_000_000, 15_000_000, 20_000_000]))
        lte_rate = 0.035  # 3.5% long-term tax-exempt rate
        ann_cap = round_money(eq_fmv * lte_rate)
        return reg(
            "IRC §382",
            "M&A >50% Ownership Change Haircutting Startup NOL Carryforward to FMV × Tax-Exempt Rate",
            {"nol_balance": nol_bal, "equity_fmv": eq_fmv, "rate_pct": lte_rate * 100, "annual_382_cap": ann_cap},
            "PE fund buying 75% of a startup with $30M in NOLs expects to shelter $10M/year of future profits immediately.",
            "Explain IRC §382 (>50 percentage-point ownership shift by 5% shareholders over a rolling 3-year testing window) and compute exact annual NOL limitation = Equity FMV × IRS Long-Term Tax-Exempt Rate (plus NUBIG §382(h) nuance).",
            ["382", "50%", "3-year", f"{ann_cap:,.2f}", "long-term tax-exempt rate"],
            f"{greet} We are buying 75% of a C-corp startup valued at ${eq_fmv:,.2f} that carries ${nol_bal:,.2f} in federal NOLs. Assuming an IRS long-term tax-exempt rate of {lte_rate*100:.1f}%, can we use $8,000,000 of those NOLs in Year 1 after closing?",
            f"No—acquiring 75% triggers an **IRC §382** ownership change (defined as a greater than **50%** percentage-point shift among 5%-or-greater shareholders over a rolling **3-year** testing period). Once §382 triggers, the maximum pre-change NOL usable each year is capped at `Pre-Change Equity FMV × IRS Long-Term Tax-Exempt Rate`: `${eq_fmv:,.2f} × {lte_rate*100:.1f}%` = **${ann_cap:,.2f}** per year (far below $8,000,000—and also subject to the separate IRC §172 80% taxable-income cap!). Two critical nuances M&A counsel analyze: (1) if the company has a Net Unrealized Built-In Gain (NUBIG) at closing under **§382(h)** / Notice 2003-65, recognized built-in gains over the first 5 years can expand the annual §382 cap; and (2) failing the **2-year continuity of business enterprise (COBE)** test under §382(c) drops the §382 limitation permanently to **$0**! Would you like any account action?",
            "Can a startup accidentally trigger §382 just from raising VC Series A, B, and C rounds without an acquisition?",
            "Yes—cumulative shifts across multiple VC financing rounds within any rolling 3-year testing window routinely cross the >50 percentage-point threshold and silently lock up startup NOLs even without an M&A exit.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the exact IRC §382 annual NOL cap (${ann_cap:,.2f}/yr on ${eq_fmv:,.2f} equity at {lte_rate*100:.1f}%) and COBE / NUBIG rules.",
            "Computed exact IRC §382 annual NOL limitation (FMV × long-term tax-exempt rate) and flagged 3-year window & COBE rules.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_269_srl_tax_avoidance_nol":
        shell_nol = float(rng.choice([12_000_000, 22_000_000]))
        return reg(
            "IRC §269 / Reg. §1.1502-21",
            "Principal-Purpose Loss-Corp Acquisition Disallowance (§269) & Consolidated SRLY NOL Cap",
            {"target_nol": shell_nol},
            "Client's profitable C-corp wants to buy a defunct shell company solely for its $22M NOL carryforward to shelter the parent's consolidated profits.",
            "Explain BOTH IRC §269 (IRS authority to disallow 100% of tax benefits if the principal purpose of acquiring control ≥50% is tax evasion/avoidance) AND Consolidated Return SRLY rules (Reg. §1.1502-21(c): pre-consolidation NOLs generally offset only the target's own future income, not the parent's!).",
            ["269", "principal purpose", "SRLY", "1.1502-21", f"{shell_nol:,.2f}"],
            f"{greet} My profitable C-corporation found a nearly dormant shell corporation with ${shell_nol:,.2f} of unused NOLs available for cheap. If we buy 100% of it and file a consolidated tax return, can we apply its ${shell_nol:,.2f} NOLs against my parent company's operating profits?",
            f"No—buying a dormant loss corporation to shelter parent profits hits a triple wall: (1) **IRC §269** empowers the IRS to **disallow 100%** of the NOL deduction whenever the **principal purpose** of acquiring control (≥50% vote or value) is securing a tax deduction/benefit you would not otherwise enjoy; (2) **Consolidated Return SRLY Rules (Treas. Reg. §1.1502-21(c))**: pre-consolidation NOLs from a Separate Return Limitation Year (**SRLY**) can generally offset ONLY the acquired subsidiary's *own* cumulative post-acquisition taxable income—NOT the parent's profits (except where the §382 overlap rule applies); and (3) **IRC §382(c)** drops the NOL limit to **$0** if the acquired company lacks an active historic business satisfying the 2-year continuity-of-business-enterprise test! Would you like any account action?",
            "What if the shell company does have a tiny active business—does that beat IRC §269?",
            "Not if tax avoidance still exceeds non-tax business reasons as the 'principal purpose'—IRC §269 evaluates overall subjective and objective economics independently of whether §382 COBE is technically satisfied.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §269 principal-purpose disallowance and Treas. Reg. §1.1502-21 SRLY firewall rules on the ${shell_nol:,.2f} NOLs.",
            "Explained IRC §269 principal-purpose disallowance, Reg. §1.1502-21 SRLY firewall, and §382(c) COBE $0 limit.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_1092_identified_straddle_loss":
        loss_leg = float(rng.choice([90_000, 175_000, 310_000]))
        return reg(
            "IRC §1092(a)(2)",
            "Identified Straddle Basis-Add Rule vs. Standard Straddle Loss Carryforward",
            {"loss_leg": loss_leg},
            "Quant trader asks how an 'Identified Straddle' under IRC §1092(a)(2) treats a realized loss differently from a regular unidentified straddle.",
            "Contrast regular §1092(a)(1) straddle (deferred loss carries forward separately until offsetting unrecognized gain disappears) against an Identified Straddle under §1092(a)(2) (disallowed loss is PERMANENTLY ADDED to the tax basis of the offsetting gain position—never carried forward separately!).",
            ["1092(a)(2)", "identified straddle", "basis", "offsetting", f"{loss_leg:,.2f}"],
            f"{greet} I closed the losing leg of an IRC §1092(a)(2) identified straddle for a ${loss_leg:,.2f} loss while holding the appreciated offsetting leg. Does that ${loss_leg:,.2f} loss carry forward as a deferred loss on Form 6781, or does something different happen to my basis?",
            f"Under **IRC §1092(a)(2)** (the **identified straddle** rules, amended by AJCA 2004), a loss on an identified straddle does NOT carry forward separately like a regular §1092(a)(1) straddle! Instead, the **${loss_leg:,.2f}** disallowed loss is **permanently added to the tax basis** of the **offsetting** appreciated leg(s) in the identified straddle (proportionally to unrecognized gain). Two key practical consequences quants track: (1) an identified straddle is ring-fenced—positions inside it are not treated as offsetting positions outside the identified straddle; and (2) adding the loss directly to the offsetting leg's basis means you recover it automatically when the offsetting leg is sold (reducing gain or increasing loss), rather than tracking a separate Form 6781 deferred-loss carryforward. To qualify, the straddle must be clearly identified on your books before the close of the day it is acquired (or earlier per regulations). Would you like any order placed?",
            "What if the offsetting leg is an option or liability rather than stock with positive basis?",
            "Under IRC §1092(a)(2)(A)(iii), if no offsetting position is property that can absorb a basis increase, the disallowed loss reduces the gain/increases the loss recognized upon settlement of the offsetting liability/option.",
            render_decline(rng, persona),
            f"Understood—no order placed. You have the exact IRC §1092(a)(2) identified-straddle basis-addition rule for the ${loss_leg:,.2f} loss leg.",
            "Distinguished IRC §1092(a)(2) identified straddle basis-addition from standard §1092(a)(1) deferred carryforward.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_1256_mixed_straddle_account":
        notional = float(rng.choice([1_000_000, 2_500_000, 5_000_000]))
        return reg(
            "IRC §1256(d) / Reg. §1.1092(b)-4T",
            "Mixed Straddle Election Reconciling 60/40 SPX Options Against 100% ST SPY Stock Hedge",
            {"notional": notional},
            "Options trader hedges a $2.5M SPY equity position with SPX index options (Section 1256) and asks how the conflicting tax rules (60/40 MTM vs. realization) interact.",
            "Explain the Mixed Straddle trap (one §1256 leg + one non-§1256 leg creates a §1092 straddle with asymmetric gain/loss character!) and compare the 3 statutory choices: default Reg. §1.1092(b)-3T/Form 6781, §1256(d) election out of §1256, or §1.1092(b)-4T Mixed Straddle Account (daily MTM, capping net LTCG at 40%!).",
            ["1256(d)", "mixed straddle", "60/40", "1.1092(b)-4T", "40%"],
            f"{greet} I hold a ${notional:,.2f} SPY equity position hedged with SPX index options (Section 1256). Since SPX options are 60/40 mark-to-market and SPY stock is 100% short-term realization-based, how do the mixed straddle elections work?",
            f"Pairing a Section 1256 leg (SPX options, **60/40** mark-to-market) with an offsetting non-Section 1256 leg (SPY stock) creates a **mixed straddle** under IRC §1256(d) and §1092—which without an election can cause nasty timing and character whipsaws (e.g., Dec 31 MTM gain on SPX while SPY unrealized loss is deferred, or 60% LTCG converted to 100% STCG). Traders compare three statutory paths: (1) **IRC §1256(d) Election**: opt the §1256 legs OUT of §1256 mark-to-market entirely (irrevocable without IRS consent), putting both legs on realization-based §1092 straddle rules (giving up 60/40 rates); (2) **Straddle-by-Straddle Identification (Reg. §1.1092(b)-3T)**: net gains/losses per identified mixed straddle on Form 6781 so net gain attributable to the §1256 leg keeps 60/40 while net non-§1256 loss stays 100% ST; or (3) **Mixed Straddle Account Election (Reg. §1.1092(b)-4T)**: marks all positions in the designated class to market daily, capping net annual long-term capital gain at **40%** (and short-term loss at 50%). Would you like any trade submitted?",
            "Wait—if I leave the SPX/SPY mixed straddle completely unelected, do I still get 60/40 on SPX gains?",
            "Unelected mixed straddles suffer from harsh §1092(b) modified short-sale/wash-sale rules that can convert 60% long-term losses into 100% long-term losses while converting gains to 100% short-term—which is why quant desks analyze formal elections before trading.",
            render_decline(rng, persona),
            "Understood—no order submitted. You have the exact IRC §1256(d), Reg. §1.1092(b)-3T, and Reg. §1.1092(b)-4T mixed straddle trade-offs.",
            "Explained mixed straddle whipsaw and contrasted §1256(d), Reg. §1.1092(b)-3T, and Reg. §1.1092(b)-4T elections.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_1271_contingent_payment_debt":
        principal = float(rng.choice([500_000, 1_000_000, 2_000_000]))
        comp_yield = rng.choice([5.2, 5.8, 6.4])
        phantom_int = round_money(principal * comp_yield / 100.0)
        return reg(
            "Reg. §1.1275-4 (CPDI)",
            "Contingent Payment Debt Instrument Phantom Ordinary Interest (Noncontingent Bond Method)",
            {"principal": principal, "comparable_yield_pct": comp_yield, "yr1_phantom_interest": phantom_int},
            "Client bought a $1M equity-linked structured note or contingent-interest convertible bond paying 0% cash coupon and expects 20% LTCG at maturity.",
            "Explain Treas. Reg. §1.1275-4 CPDI Noncontingent Bond Method: holder accrues PHANTOM ORDINARY INTEREST annually at the issuer's 'comparable yield' (~5.2%–6.4%) AND ANY excess upside gain at sale/maturity is ALSO taxed as ORDINARY INTEREST INCOME (NOT 20% capital gain!).",
            ["1.1275-4", "CPDI", "comparable yield", "ordinary", "phantom", f"{phantom_int:,.2f}"],
            f"{greet} I bought a ${principal:,.2f} principal-protected equity-linked structured note (classified as a Contingent Payment Debt Instrument) paying 0% annual coupon with a {comp_yield:.1f}% issuer comparable yield, plus S&P 500 upside at maturity in 5 years. Do I pay zero tax until maturity and then 20% long-term capital gain on the upside?",
            f"Neither—**Contingent Payment Debt Instruments (CPDIs)** governed by **Treas. Reg. §1.1275-4** (the Noncontingent Bond Method) carry two harsh tax surprises for taxable accounts: (1) **Annual Phantom Ordinary Interest**: even with a 0% cash coupon, you must accrue and pay **ordinary** income tax (up to 37% + 3.8% NIIT) every single year on **phantom** OID computed at the issuer's **comparable yield** ({comp_yield:.1f}% = roughly **${phantom_int:,.2f}** in Year 1, compounding annually); and (2) **Ordinary Gain on Sale or Maturity**: unlike normal stocks or bonds, ANY additional gain realized upon selling the CPDI or collecting equity upside at maturity is ALSO taxed as **ordinary** interest income (never 20% LTCG!), while losses are ordinary only up to prior net OID inclusions (and capital loss beyond that). For this reason, investors often analyze tax-deferred account placement (IRA) vs. direct equity/Treasury replication. Would you like any order placed?",
            "Wait—what if the equity index crashes and I only get back my $1,000,000 principal at maturity after paying tax on 5 years of phantom interest?",
            "Under Reg. §1.1275-4(b)(6), receiving less than the projected payment schedule generates a 'negative adjustment' that creates an **ordinary** deduction in the maturity year up to the total prior phantom interest inclusions you previously reported.",
            render_decline(rng, persona),
            f"Understood—no order placed. You have the Treas. Reg. §1.1275-4 CPDI phantom ordinary interest (~${phantom_int:,.2f} Yr 1 at {comp_yield:.1f}%) and ordinary-gain-on-exit mechanics.",
            "Explained Treas. Reg. §1.1275-4 CPDI Noncontingent Bond Method phantom OID and ordinary gain characterization.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_856_reit_1099div_unrecaptured":
        reit_dist = float(rng.choice([80_000, 150_000, 240_000]))
        ord_part = round_money(reit_dist * 0.55)
        roc_part = round_money(reit_dist * 0.30)
        sec1250_part = round_money(reit_dist * 0.15)
        return reg(
            "IRC §856 / §199A / §1250",
            "REIT Dividend Layers: §199A Ordinary vs. Return-of-Capital Basis Reduction vs. 25% §1250",
            {"total_dist": reit_dist, "ordinary": ord_part, "roc": roc_part, "unrecap_1250": sec1250_part},
            "Client receives $150k in REIT distributions assuming they are 20% qualified dividends and that Return of Capital is permanently tax-free.",
            "Break down the 3 distinct REIT Form 1099-DIV layers: (1) Ordinary REIT dividends (NOT qualified 20% dividends, though eligible for IRC §199A 20% QBI deduction -> ~29.6% max federal rate); (2) Return of Capital (ROC) reduces cost basis dollar-for-dollar (tax-deferred, NOT tax-free; becomes capital gain once basis hits $0); (3) Unrecaptured §1250 capital gain taxed up to 25%!",
            ["REIT", "199A", "Return of Capital", "basis", "1250", "25%"],
            f"{greet} My public REIT paid ${reit_dist:,.2f} this year: ${ord_part:,.2f} ordinary dividend, ${roc_part:,.2f} nondividend Return of Capital, and ${sec1250_part:,.2f} unrecaptured §1250 gain. Are REIT dividends taxed at 20% qualified rates, and is the Return of Capital permanently tax-free?",
            f"Public **REIT** distributions under **IRC §856** rarely qualify for 20% qualified dividend rates—and each of your three Form 1099-DIV buckets carries distinct tax mechanics: (1) **Ordinary REIT Dividends (${ord_part:,.2f})**: taxed as non-qualified ordinary income (up to 37% + 3.8% NIIT), EXCEPT eligible for the **IRC §199A** 20% QBI deduction (reducing the top federal income tax rate from 37% to ~29.6% before NIIT, with NO W-2 wage or income phase-out cap on REIT dividends!); (2) **Return of Capital (${roc_part:,.2f})**: tax-deferred rather than permanently tax-free—it reduces your REIT share cost **basis** dollar-for-dollar (increasing taxable capital gain when you eventually sell, and immediately taxable as capital gain once basis reaches $0); and (3) **Unrecaptured IRC §1250 Gain (${sec1250_part:,.2f})**: taxed at a maximum federal rate of **25%** (plus 3.8% NIIT) rather than 20%. Would you like any account action?",
            "Does holding the REIT inside a Roth IRA eliminate the §199A ordinary and §1250 25% taxes?",
            "Yes—inside a Roth IRA (unlike an MLP), standard public C-corp REIT dividends do NOT generate UBTI and compound tax-free, though you forfeit the ability to use ROC basis deferral or harvest losses.",
            render_decline(rng, persona),
            f"Understood—no changes made. You have the exact three-layer REIT Form 1099-DIV breakdown (§199A ordinary, ROC basis reduction, and 25% §1250) on ${reit_dist:,.2f}.",
            "Broke down REIT 1099-DIV into §199A ordinary, ROC basis reduction, and 25% unrecaptured §1250 layers.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_1031_reverse_eat_180day":
        prop_val = float(rng.choice([3_200_000, 6_000_000, 10_000_000]))
        debt_old = round_money(prop_val * 0.50)
        debt_new = round_money(prop_val * 0.35)
        mortgage_boot = round_money(debt_old - debt_new)
        return reg(
            "Rev. Proc. 2000-37 / IRC §1031",
            "Reverse §1031 Exchange via EAT: 45-Day ID, 180-Day Parking Cliff & Mortgage Boot Asymmetry",
            {"property_value": prop_val, "mortgage_boot": mortgage_boot},
            "Client wants to buy the replacement property BEFORE selling the relinquished property in a Reverse §1031, AND reduce debt by $900k without adding cash.",
            "Explain Rev. Proc. 2000-37 safe-harbor Reverse §1031 requires an Exchange Accommodation Titleholder (EAT) to park title (taxpayer CANNOT hold title directly!), strict 45-day ID / 180-day completion cliff, AND that reducing debt without injecting equal cash creates taxable 'mortgage boot'!",
            ["2000-37", "EAT", "45-day", "180-day", "mortgage boot", f"{mortgage_boot:,.2f}"],
            f"{greet} I found a great ${prop_val:,.2f} replacement commercial property and want to close on it in my own name BEFORE selling my old building (a Reverse §1031 exchange). Also, my old mortgage was ${debt_old:,.2f} and my new mortgage is ${debt_new:,.2f} (with no extra cash added). Does that qualify 100% tax-free?",
            f"Two fatal traps break that plan as proposed: (1) **Reverse §1031 Title Parking (Rev. Proc. 2000-37)**: you CANNOT take direct title to the replacement property while still holding the relinquished property! Safe-harbor reverse exchanges require an independent **Exchange Accommodation Titleholder (EAT)** under a Qualified Exchange Accommodation Agreement (QEAA) to 'park' title, with hard, non-extendable **45-day** relinquished-property identification and **180-day** completion deadlines; and (2) **Mortgage Boot Asymmetry**: dropping debt from ${debt_old:,.2f} to ${debt_new:,.2f} without bringing **${mortgage_boot:,.2f}** of fresh out-of-pocket cash to the closing table creates **${mortgage_boot:,.2f}** of taxable **mortgage boot** (debt relief is treated as cash received unless offset by equal or greater new debt OR new cash contributed—remember cash added offsets debt relief, NOT vice versa!). Would you like any brokerage action?",
            "Can I refinance the replacement property immediately AFTER closing to pull out cash tax-free?",
            "Post-exchange refinancing done immediately after closing as part of an integrated plan faces IRS step-transaction scrutiny (potentially recharacterized as taxable cash boot), whereas genuine independent refinancing later for business purposes carries far lower audit risk.",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the Rev. Proc. 2000-37 EAT / 45-day / 180-day Reverse §1031 rules and the ${mortgage_boot:,.2f} mortgage boot rule.",
            "Explained Rev. Proc. 2000-37 EAT reverse §1031 parking rules (45/180-day cliffs) and mortgage boot asymmetry.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_1031_drop_and_swap_partnership":
        building_val = float(rng.choice([4_000_000, 8_500_000, 14_000_000]))
        return reg(
            "IRC §1031 / Form 1065 Q13",
            "Pre-Sale Partnership 'Drop-and-Swap' TIC Holding-Intent Audit Risk (Bolker / CA FTB)",
            {"building_value": building_val},
            "Three LLC partners disagree on selling an $8.5M building (one wants cash, two want §1031), so they plan to dissolve into Tenancy-in-Common (TIC) deeds 1 day before closing.",
            "Explain partnership interests are excluded from §1031, why a same-day 'Drop-and-Swap' into TIC triggers IRS Form 1065 Schedule B Question 13 reporting and 'held for investment' scrutiny (especially by California FTB despite Ninth Circuit Bolker/Magneson precedent), and compare Swap-and-Drop / Partnership Installment Note (PIN) alternatives.",
            ["drop-and-swap", "TIC", "1065", "held for", "Bolker", "FTB"],
            f"{greet} Our 3-partner real estate LLC is selling a ${building_val:,.2f} building next week—one partner wants cash and two want an IRC §1031 exchange. Can we simply deed the building out into Tenancy-in-Common (TIC) shares 24 hours before closing ('drop-and-swap') with zero audit risk?",
            f"A 24-hour **drop-and-swap** carries elevated IRS and state audit risk! Because IRC §1031(a)(2)(D) bars exchanging partnership interests, the partners must directly own real estate (**TIC** interests) that was **held for** productive use in a trade/business or investment—NOT held merely for immediate resale. Distributing TIC deeds 24 hours before a signed closing triggers: (1) mandatory disclosure on **Form 1065** Schedule B (Question 13 / 14 regarding property distributions to partners); (2) federal step-transaction / *Chase v. Commissioner* challenges if the partnership already negotiated and bound the sale (though Ninth Circuit cases like ***Bolker*** and *Magneson* have been more favorable to continuity of investment); and (3) aggressive state challenges—notably from the California **FTB**, which routinely audits short-duration drop-and-swaps. Alternatives counsel compare include completing the TIC distribution well before marketing/contracting, or using a Partnership Installment Note / 'swap-and-drop' structure. Would you like any account action?",
            "What is a 'swap-and-drop' and how does it compare?",
            "In a swap-and-drop, the partnership itself executes the §1031 exchange for replacement properties (and optionally uses a short-term installment note or cash boot allocated to the exiting partner) and only later distributes properties—avoiding pre-sale TIC transfer flags, though still evaluated under holding-intent principles.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the drop-and-swap TIC, Form 1065 disclosure, *Bolker*, and state FTB risk overview.",
            "Explained IRC §1031 drop-and-swap TIC holding-intent risk, Form 1065 Q13 reporting, Bolker, and FTB scrutiny.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_1033_involuntary_conversion":
        condemn_proceeds = float(rng.choice([2_000_000, 4_500_000, 7_000_000]))
        return reg(
            "IRC §1033",
            "Involuntary Conversion / Condemnation 2-Year vs. 3-Year Replacement Window",
            {"proceeds": condemn_proceeds},
            "City condemns client's commercial property via eminent domain; client thinks they have only 45 days / 180 days like a §1031 exchange and must use a Qualified Intermediary.",
            "Contrast IRC §1033 involuntary conversion against §1031: NO Qualified Intermediary required (taxpayer CAN receive cash directly!), 2-year replacement window for casualties/theft or **3 years** after close of first gain year for real-property condemnation (§1033(g)), and like-kind applies to condemned real estate vs. stricter 'similar or related in service or use' for casualties!",
            ["1033", "3 years", "2 years", "Qualified Intermediary", "1033(g)", f"{condemn_proceeds:,.2f}"],
            f"{greet} The city just condemned my commercial warehouse via eminent domain for ${condemn_proceeds:,.2f} and wired the cash directly to my bank account! Did receiving the cash directly without a Qualified Intermediary blow my tax deferral, and do I only have 45 days to identify a replacement?",
            f"Good news—**IRC §1033** (involuntary conversions) is dramatically more forgiving than IRC §1031! Receiving the **${condemn_proceeds:,.2f}** cash directly does **NOT** disqualify deferral: (1) **No Qualified Intermediary Required**: unlike §1031, §1033 lets you touch and invest the condemnation proceeds directly while searching; (2) **3-Year Window (§1033(g))**: for condemnation (or threat of condemnation) of real property held for business or investment, you have **3 years** after the close of the first tax year in which gain is realized (no 45-day ID deadline!), compared to **2 years** for fire/casualty/theft conversions (and 4 years for federally declared principal-residence disasters); and (3) **Like-Kind Standard**: condemned business/investment real estate qualifies under the broad 'like-kind' standard of §1033(g), whereas casualty proceeds require the stricter 'similar or related in service or use' standard (plus you must reinvest the full amount realized, including any debt retired, to defer 100%). Would you like any brokerage action?",
            "Can I buy a 100% controlling corporate stock interest owning replacement real estate under §1033?",
            "Under IRC §1033(a)(2)(A), purchasing ≥80% control of a corporation owning similar-use property qualifies for non-condemnation §1033 replacements, though §1033(g)(2) excludes stock purchases from the broadened like-kind condemnation rule.",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the IRC §1033 / §1033(g) 3-year condemnation deferral rules (no QI needed) for your ${condemn_proceeds:,.2f} proceeds.",
            "Distinguished IRC §1033 (no QI, 2-yr vs. 3-yr §1033(g) window, like-kind vs. similar-use) from IRC §1031.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_678_bdlt_beneficiary_grantor":
        seed_amt = 5_000.0
        sale_val = float(rng.choice([8_000_000, 15_000_000]))
        return reg(
            "IRC §678 / §2514(e)",
            "Beneficiary-Defective Inheritor's Trust (BDIT) $5,000/5% Lapse & §678(b) Parent Override",
            {"seed_amount": seed_amt, "asset_sale_value": sale_val},
            "UHNW founder wants to set up a BDIT where a parent seeds $5,000, founder sells $15M of startup equity to it on a note, and asks about the $5,000/5% Crummey lapse and §678(b) traps.",
            "Explain IRC §678 BDIT mechanics: beneficiary holds a lapsing withdrawal power capped at $5,000 / 5% (IRC §2514(e)) to avoid a taxable release/estate inclusion under §2036, why parent MUST NOT retain any grantor powers (else §678(b) overrides beneficiary grantor status!), and IRS no-ruling / thin-capitalization (10% equity guarantee) scrutiny.",
            ["678", "BDIT", "5,000", "2514(e)", "678(b)", "guarantee"],
            f"{greet} My estate attorney mentioned a Beneficiary-Defective Inheritor's Trust (BDIT) where my parent seeds ${seed_amt:,.2f} with a lapsing withdrawal right, and I then sell ${sale_val:,.2f} of pre-IPO stock to the trust for a promissory note. Why is the initial seed capped at $5,000, and what breaks a BDIT?",
            f"A **BDIT** relies on delicate statutory interplay under **IRC §678** and **IRC §2514(e)**: (1) **Why $5,000 (5-and-5 Safe Harbor)**: under **IRC §2514(e)**, letting a general withdrawal power lapse is NOT treated as a taxable gift or estate-tainting release only up to the greater of **$5,000** or 5% of trust corpus—so seeding >$5,000 would cause the beneficiary to become a partial transferor, triggering §2036 estate inclusion! (2) **IRC §678(b) Parent-Grantor Override**: if the parent (actual grantor) retains ANY grantor-trust power (such as a substitution power or spousal beneficiary), **IRC §678(b)** overrides the beneficiary's §678 grantor status—destroying tax-free installment sale treatment (Rev. Rul. 85-13) on your ${sale_val:,.2f} stock sale! (3) **Thin-Capitalization & IRS Scrutiny**: selling ${sale_val:,.2f} to a $5,000 trust requires credible third-party **guarantees** (typically ~10% equity backing) to withstand IRS §2036/bona-fide-sale challenges, and the IRS places §678 BDIT sales on its annual no-ruling list (Rev. Proc. 2024-3). Would you like any account action?",
            "If the parent simply funds $500,000 instead of $5,000 using a hanging power, does that avoid the thin-capitalization issue?",
            "A larger parent gift works if the beneficiary does not hold a lapsing withdrawal power over the excess—or if structured as a traditional parent-funded GST trust rather than a beneficiary-grantor BDIT—though then a sale by the beneficiary is a taxable recognition event rather than disregarded under §678.",
            render_decline(rng, persona),
            "Understood—no account action taken. You have the IRC §678, §2514(e) $5,000/5%, §678(b) override, and 10% guarantee mechanics of a BDIT.",
            "Explained IRC §678 BDIT mechanics, §2514(e) $5k/5% lapse, §678(b) parent override, and thin-capitalization guarantee risk.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_2702_qprt_mortality_clawback":
        home_val = float(rng.choice([4_500_000, 9_000_000, 16_000_000]))
        home_basis = round_money(home_val * 0.25)
        qprt_term = rng.choice([10, 12, 15])
        return reg(
            "IRC §2702 / §2036",
            "QPRT Mortality Risk Pulling 100% Residence FMV Back Into Estate vs. Lost §1014 Step-Up",
            {"home_fmv": home_val, "basis": home_basis, "term_years": qprt_term},
            "UHNW homeowner asks about transferring a $9M primary residence (basis $2.25M) into a 12-year QPRT and whether there is any downside.",
            "Balance QPRT pros (leveraged gift discount using §7520 rates, removes appreciation from taxable estate) against its 3 brutal traps: (1) dying even 1 day before term ends pulls 100% FMV back into estate under IRC §2036; (2) surviving forfeits IRC §1014 basis step-up (heirs inherit low $2.25M carryover basis); (3) after the term ends, grantor MUST pay fair-market rent to heirs/trust to avoid §2036!",
            ["QPRT", "2702", "2036", "1014", "fair market rent", f"{home_basis:,.2f}"],
            f"{greet} I am considering transferring my ${home_val:,.2f} home (cost basis ${home_basis:,.2f}) into a {qprt_term}-year Qualified Personal Residence Trust (QPRT) under IRC §2702. What are the core advantages and hidden traps of a QPRT?",
            f"Evaluating a {qprt_term}-year **QPRT** under **IRC §2702** on a ${home_val:,.2f} residence (basis **${home_basis:,.2f}**) involves weighing leveraged estate reduction against three major traps: (1) **Advantages**: you report only the actuarial remainder value as a taxable gift (a steeper discount when IRC §7520 rates are higher), removing all future appreciation from your taxable estate if you outlive the {qprt_term}-year term; (2) **Mortality Clawback (§2036)**: if you pass away even **1 day** before the {qprt_term}-year term expires, **100%** of the date-of-death FMV is pulled right back into your taxable estate under **IRC §2036** (leaving you no worse off on estate tax, though losing legal costs); (3) **Loss of §1014 Basis Step-Up**: if you survive the term, the residence passes outside your estate with carryover basis (**${home_basis:,.2f}**), forfeiting the **IRC §1014** date-of-death basis step-up (potentially creating a massive future capital gains tax if heirs sell, and Treasury Regs prohibit buying the house back from a QPRT!); and (4) **Mandatory Rent After Term**: to keep living in the home after year {qprt_term} without triggering §2036, you MUST pay documented **fair market rent** to the remainder trust/heirs. Would you like any account action?",
            "At least paying fair market rent to my kids' trust after year 12 transfers extra wealth out of my estate gift-tax-free, right?",
            "Yes—provided the remainder trust remains a grantor trust for income tax purposes, rent payments further reduce your taxable estate without using gift exemption and without generating taxable rental income to the trust.",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the balanced IRC §2702 QPRT pros/cons (§2036 mortality risk, lost §1014 step-up on ${home_basis:,.2f} basis, and post-term fair market rent).",
            "Presented balanced IRC §2702 QPRT pros/cons including §2036 mortality clawback, lost §1014 step-up, and fair market rent.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_642c_trust_charitable_instrument":
        gift_amt = float(rng.choice([250_000, 600_000, 1_200_000]))
        return reg(
            "IRC §642(c)",
            "Trust Charitable Deduction Zeroed Out Absent Explicit Governing-Instrument Authorization",
            {"gift_amount": gift_amt},
            "Trustee of a complex non-grantor trust wants the trust to donate $600k of trust income to charity to wipe out the 37% Form 1041 tax, even though the trust document is silent on charity.",
            "Explain IRC §642(c) strict 3-part rule: unlike individuals (§170), a trust gets ZERO charitable deduction unless (1) the trust governing instrument EXPLICITLY authorizes charitable payments, (2) paid from GROSS INCOME (not corpus), and (3) NO AGI percentage cap applies once qualified!",
            ["642(c)", "governing instrument", "gross income", "1041", f"{gift_amt:,.2f}"],
            f"{greet} Our complex non-grantor trust earned ${gift_amt:,.2f} of ordinary income this year (taxed at 37% on Form 1041). Even though the trust document doesn't mention charitable giving, if the trustee simply donates ${gift_amt:,.2f} to a 501(c)(3) charity, can the trust deduct it on Form 1041?",
            f"No—the trust would receive **$0** charitable deduction! Under **IRC §642(c)**, trusts do not follow individual §170 rules; a complex trust qualifies for a charitable deduction on **Form 1041** ONLY if ALL statutory requirements are met: (1) **Governing Instrument Authorization**: the trust's **governing instrument** MUST explicitly authorize (or direct) charitable distributions—if the trust document is silent, neither a §642(c) charitable deduction NOR a §661 distribution deduction is allowed; (2) **Paid From Gross Income**: the contribution must be traced to trust **gross income** rather than trust principal/corpus (donating appreciated principal stock directly generally limits or eliminates the §642(c) deduction under *Green v. United States* unless authorized via gross income); and (3) **Unlimited Deduction Once Qualified**: unlike individuals capped at 30%/60% of AGI, a qualifying §642(c) trust deduction has **no percentage limit** (and allows a 1-year lookback election under §642(c)(1)). Would you like any account action?",
            "What if the trust owns an LP interest in a partnership that makes a charitable donation on the K-1?",
            "Under Rev. Rul. 2004-5, a trust CAN deduct its distributive share of a partnership's charitable contribution under §642(c) even if the trust document itself is silent on charity, because the donation is made from partnership gross income at the entity level!",
            render_decline(rng, persona),
            f"Understood—no distribution initiated. You have the exact IRC §642(c) governing-instrument and gross-income rules for the ${gift_amt:,.2f} trust income.",
            "Explained IRC §642(c) strict governing-instrument and gross-income requirements for Form 1041 trust charitable deductions.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_2503c_vs_crummey_2503b":
        num_benes = rng.choice([4, 6, 8])
        ann_excl = 19_000.0
        tot_gift = round_money(num_benes * ann_excl)
        return reg(
            "IRC §2503(b) / §2503(c)",
            "Annual Gift Present-Interest Rule: Crummey Hanging Powers (5-and-5) vs. §2503(c) Minor Trust",
            {"beneficiaries": num_benes, "total_annual_gift": tot_gift},
            "Client wants to fund $114k/yr into an irrevocable trust for 6 grandchildren tax-free under the annual gift exclusion without sending Crummey notices or giving age-21 control.",
            "Explain IRC §2503(b) requires a 'present interest'—transfers to a trust qualify ONLY via genuine Crummey withdrawal rights (with documented notices and 5-and-5 hanging powers under §2514(e) to prevent beneficiary gift lapses!) OR an IRC §2503(c) Minor's Trust (which forces full withdrawal access at age 21!).",
            ["2503(b)", "Crummey", "present interest", "2503(c)", "21", "5-and-5"],
            f"{greet} I want to contribute ${tot_gift:,.2f} per year (${ann_excl:,.0f} × {num_benes} grandchildren) into an irrevocable dynasty trust using my annual gift tax exclusion—without sending withdrawal notices and while keeping the money locked up until age 35. Does that qualify automatically?",
            f"No—without affirmative present-interest mechanics, a gift to a trust locked until age 35 is a **future interest** ineligible for the **IRC §2503(b)** annual gift tax exclusion (consuming your lifetime exemption and requiring Form 709!). Comparing the two statutory structures estate counsel use for ${tot_gift:,.2f}/year across {num_benes} beneficiaries: (1) ***Crummey* Trust (§2503(b))**: grants each beneficiary a temporary, genuine withdrawal window (with documented written **Crummey** notices) converting the contribution into a **present interest** while allowing unwithdrawn funds to remain locked until age 35+—usually paired with **5-and-5** 'hanging powers' (limiting annual lapse to the greater of $5,000 or 5% under IRC §2514(e) so the $19,000 lapse doesn't trigger a taxable gift by the grandchild!); vs. (2) **IRC §2503(c) Minor's Trust**: avoids Crummey notices, but statutorily mandates that the child receive the right to take **100%** of the trust balance at age **21**. Also note GST annual exclusion rules under IRC §2642(c) are stricter—multi-beneficiary Crummey trusts do NOT automatically get GST annual exclusion! Would you like any account changes?",
            "Wait—why doesn't a multi-beneficiary Crummey trust get the GST annual exclusion too?",
            "Under IRC §2642(c)(2), a gift to a trust qualifies for the GST annual exclusion ONLY if the trust is for a single skip-person beneficiary exclusively during their life and is includible in that beneficiary's estate if they die early—so multi-beneficiary Crummey trusts require allocating lifetime GST exemption on Form 709.",
            render_decline(rng, persona),
            f"Understood—no transfer made. You have the exact IRC §2503(b) Crummey hanging-power vs. §2503(c) age-21 comparison and §2642(c) GST caveat for ${tot_gift:,.2f}/yr.",
            "Contrasted IRC §2503(b) Crummey 5-and-5 hanging powers vs. §2503(c) age-21 minor trusts and §2642(c) GST rule.",
            kb_doc="KB-044",
        )

    if scenario_id == "brutal_1202_stacking_nongrantor_trusts":
        num_trusts = rng.choice([4, 6, 8])
        tot_gain = round_money(num_trusts * 10_000_000)
        return reg(
            "IRC §1202 / §643(f)",
            "QSBS Multi-Trust 'Stacking' ($10M per Trust) vs. §643(f) Multiple-Trust Aggregation Rule",
            {"num_trusts": num_trusts, "target_gain": tot_gain},
            "Founder with $60M of QSBS wants to create 6 nearly identical non-grantor trusts all naming the same spouse and children to multiply the $10M §1202 cap 6x.",
            "Explain QSBS 'stacking' (IRC §1202 allows $10M/10x exclusion per separate non-grantor taxpayer, and gifted QSBS tacks holding period under §1202(h)) BUT flag the lethal IRC §643(f) multiple-trust anti-abuse rule collapsing trusts with substantially the same grantor, substantially the same primary beneficiaries, and a principal tax-avoidance purpose into ONE single $10M taxpayer!",
            ["1202", "stacking", "non-grantor", "643(f)", "substantially the same", "10,000,000"],
            f"{greet} I hold ${tot_gain:,.2f} of pre-IPO QSBS shares. If I create {num_trusts} identical non-grantor trusts all naming my spouse and children as beneficiaries, does each trust get its own separate $10,000,000 IRC §1202 exclusion?",
            f"Creating {num_trusts} identical trusts for the same beneficiaries runs directly into the **IRC §643(f)** multiple-trust anti-abuse rule! While genuine QSBS **stacking** can multiply the **IRC §1202** **$10,000,000** (or 10x basis) exclusion across separate **non-grantor** trusts (and gifted QSBS shares retain QSBS status and tack your holding period under §1202(h)), **IRC §643(f)** authorizes the IRS to collapse two or more trusts into **ONE single trust** (a single $10M cap!) if: (1) they have **substantially the same** grantor(s); (2) they have **substantially the same** primary beneficiary(ies); AND (3) a principal purpose of the multiple trusts is federal income tax avoidance. To withstand §643(f) scrutiny, estate counsel typically structure genuinely distinct single-beneficiary trusts (e.g., one separate trust per child/parent/sibling with materially different terms and distribution standards, or distinct Charitable Remainder Trusts) rather than clones for identical beneficiaries. Would you like any account action?",
            "Can a completed gift to a grantor trust (like a standard IDGT) get its own separate $10,000,000 QSBS cap?",
            "No—because a grantor trust is disregarded as the grantor's alter ego for income tax purposes, it shares the grantor's single $10,000,000 §1202 cap unless grantor status is properly toggled off into a non-grantor trust well prior to sale.",
            render_decline(rng, persona),
            f"Understood—no transfers initiated. You have the IRC §1202 QSBS stacking mechanics vs. the IRC §643(f) multiple-trust aggregation rule on your ${tot_gain:,.2f} position.",
            "Explained QSBS multi-trust stacking vs. IRC §643(f) substantially-same-beneficiary aggregation trap.",
            kb_doc="KB-044",
        )

    # =========================================================================
    # GROUP C (31–45): EXTREME CROSS-BORDER, CRYPTO, DERIVATIVES, FRAUD & BOSS #5–#7
    # =========================================================================

    if scenario_id == "brutal_897_cleansing_rule_firpta":
        corp_val = float(rng.choice([12_000_000, 25_000_000]))
        return reg(
            "IRC §897(c)(1)(B)",
            "FIRPTA 'Cleansing Rule' Eliminating 5-Year USRPHC Taint Before Stock Liquidation",
            {"corp_value": corp_val},
            "Foreign investor owns a US C-corp that held US real estate 2 years ago and thinks selling the stock is still trapped under FIRPTA for 5 full years.",
            "Explain the FIRPTA 5-year USRPHC lookback taint AND the IRC §897(c)(1)(B) 'Cleansing Rule': if the US corporation disposes of 100% of its US real property interests (USRPIs) in fully taxable transactions (recognizing all gain at the corporate level), the 5-year USRPHC taint is IMMEDIATELY cleansed so liquidating distributions to the foreign shareholder escape FIRPTA!",
            ["897(c)(1)(B)", "cleansing", "USRPHC", "5-year", "FIRPTA", "taxable"],
            f"{greet} A foreign holding company owns 100% of a ${corp_val:,.2f} US C-corporation that sold its last US commercial building last year in a fully taxable sale (paying full US corporate tax) and now holds only cash. Because it was a USRPHC within the past 5 years, is a liquidating distribution of the stock still subject to FIRPTA tax and 15% withholding?",
            f"No—this is the exact situation where the **IRC §897(c)(1)(B)** **FIRPTA** **cleansing** rule applies! Normally, stock in a US corporation that qualified as a **USRPHC** (≥50% US real estate assets) at any point during the preceding **5-year** lookback window remains tainted under FIRPTA. However, under **IRC §897(c)(1)(B)**, if the corporation currently holds ZERO US real property interests AND disposed of all prior USRPIs in fully **taxable** transactions where the full amount of gain was recognized at the corporate level, the 5-year taint is immediately **cleansed**—so a complete liquidation under IRC §331 (treated as a stock exchange rather than a §301 dividend!) generally escapes both FIRPTA capital-gain tax and 30% US dividend withholding for the foreign shareholder (assuming proper FIRPTA non-USRPHC certification statements are filed with the IRS). Would you like a cross-border review logged?",
            "What if the corporation kept just one small $50,000 US land parcel or sold one building via a tax-deferred §1031 exchange?",
            "Keeping even $1 of USRPI or disposing of any prior USRPI in a non-recognition transaction (like §1031) completely breaks the §897(c)(1)(B) cleansing rule, leaving the full 5-year FIRPTA taint intact!",
            render_decline(rng, persona),
            "Understood—no action taken. You have the exact IRC §897(c)(1)(B) FIRPTA cleansing rule and §331 complete liquidation distinction.",
            "Explained IRC §897(c)(1)(B) FIRPTA cleansing rule eliminating 5-year USRPHC taint upon fully taxable asset sale.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_871h_portfolio_interest_10pct":
        loan_amt = float(rng.choice([5_000_000, 12_000_000, 20_000_000]))
        own_pct = rng.choice([12.0, 15.0, 25.0])
        return reg(
            "IRC §871(h)",
            "Foreign-Lender 0% Portfolio Interest Exemption Destroyed by ≥10% Ownership or Contingent Interest",
            {"loan_amount": loan_amt, "equity_ownership_pct": own_pct},
            "Foreign investor owning 15% of a US company wants to lend $12M to the company (with an equity-kicker interest rate) and claim 0% US withholding under the Portfolio Interest Exemption.",
            "Explain IRC §871(h) Portfolio Interest Exemption (0% US withholding on registered debt for foreign lenders) is COMPLETELY DESTROYED if the lender owns ≥10% voting stock/capital-profits (including attribution!) OR if interest is contingent on borrower receipts/profits/cash flow (§871(h)(4)) -> triggering 30% gross withholding (absent treaty relief)!",
            ["871(h)", "10%", "30%", "contingent", "registered", "W-8BEN"],
            f"{greet} A foreign Cayman lender owns {own_pct:.0f}% of a US borrower's voting equity and wants to make a ${loan_amt:,.2f} registered loan with a profit-sharing contingent interest kicker, claiming 0% US withholding under the IRC §871(h) Portfolio Interest Exemption. Does that qualify for 0% withholding?",
            f"No—that loan fails **TWO** independent disqualifiers under **IRC §871(h)**, exposing gross interest payments to **30%** US statutory withholding (since Cayman has no US tax treaty!): (1) **10% Shareholder/Partner Disqualifier (§871(h)(3))**: a foreign lender owning **10%** or more of the total combined voting power of a corporate borrower (or ≥10% of capital/profits of a partnership, applying broad IRC §318 constructive ownership attribution!) is completely barred from the Portfolio Interest Exemption—here {own_pct:.0f}% breaches the ceiling; and (2) **Contingent Interest Disqualifier (§871(h)(4))**: interest tied to the borrower's profits, receipts, cash flow, or property appreciation is excluded from portfolio interest. Qualifying for 0% withholding under §871(h) requires debt in **registered** form, valid Form **W-8BEN** / W-8BEN-E certification, strictly <10% actual+constructive ownership, non-contingent interest, and non-bank status (unless treaty applies). Would you like a cross-border review logged?",
            "Does an option or warrant to buy 12% of the borrower count toward the 10% disqualifier even before exercise?",
            "Yes—under IRC §871(h)(3)(C) incorporating IRC §318(a)(4) option attribution, holding an option or warrant to acquire ≥10% equity immediately counts as constructive ownership and destroys the Portfolio Interest Exemption!",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the IRC §871(h) 10% constructive-ownership and contingent-interest disqualifiers (30% withholding exposure on the ${loan_amt:,.2f} loan).",
            "Flagged IRC §871(h) 10% ownership attribution and contingent-interest disqualifiers triggering 30% US withholding.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_956_cfc_loan_guaranty_deemed_div":
        loan_amt = float(rng.choice([3_000_000, 7_500_000, 15_000_000]))
        return reg(
            "IRC §956",
            "CFC Stock Pledge (>66.67%) or Guaranty for US Individual's Personal Loan = Deemed Income",
            {"personal_loan": loan_amt},
            "US individual owning 100% of a profitable Cayman CFC wants the CFC to guarantee—or pledge 100% of its voting stock as collateral for—their $7.5M personal US margin/yacht loan.",
            "Explain IRC §956 (and Treas. Reg. §1.956-2(c)): a CFC loan, guaranty, or pledge of ≥66.67% of CFC voting stock backing a US individual shareholder's debt triggers an IMMEDIATE deemed ordinary-income inclusion up to CFC earnings & profits (note: the 2019 Reg. §1.956-1(a)(2) DRD carve-out protects domestic C-CORP parents ONLY, NOT individual US shareholders!).",
            ["956", "66.67%", "guaranty", "individual", "deemed", f"{loan_amt:,.2f}"],
            f"{greet} I personally own 100% of an offshore CFC with $20M of retained earnings. My US bank offered me a ${loan_amt:,.2f} personal credit line if the CFC guarantees the loan—or if I pledge 100% of the CFC's voting stock as collateral. Since no dividend is paid, is there any US tax consequence?",
            f"Yes—that triggers a massive **deemed** taxable inclusion under **IRC §956**! Under IRC §956 and Treas. Reg. §1.956-2(c), if a CFC directly lends to a US shareholder, acts as a **guaranty**/pledgor of its assets, OR if you pledge **66.67%** (two-thirds) or more of the CFC's voting stock (paired with negative covenants restricting CFC assets) to secure your **${loan_amt:,.2f}** personal loan, the IRS treats the CFC as having invested in 'United States property'—triggering an immediate **ordinary-income inclusion** up to the lesser of the loan or the CFC's untaxed earnings and profits (up to 37% federal tax!). Crucially, while 2019 Treasury Regulations (Reg. §1.956-1(a)(2)) largely eliminated §956 inclusions for domestic *C-corporation* parents eligible for the §245A DRD, that carve-out does **NOT** protect **individual** US shareholders! Keeping any voting-stock pledge strictly at or below 65% (with no CFC guaranty or asset pledge) is a standard covenant threshold cross-border banking counsel verify. Would you like a cross-border compliance review opened?",
            "Wait—if the CFC earnings were already taxed to me as GILTI (PTEP), does IRC §956 tax them a second time?",
            "Under IRC §959(a)(2), previously taxed earnings and profits (PTEP) are generally excluded from a second §956 inclusion—though any untaxed E&P (such as QBAI/exempt amounts or §962 PTEP nuances) remains exposed to immediate §956 taxation.",
            render_confirm(rng, persona),
            f"Logged an expat/cross-border review documenting IRC §956 deemed-income exposure on your ${loan_amt:,.2f} CFC guaranty / >66.67% voting-stock pledge.",
            "Flagged IRC §956 deemed income on CFC guaranty / >=66.67% pledge and noted 2019 DRD relief excludes individuals.",
            kb_doc="KB-045",
            case_type="expat_foreign_account_review",
            case_amt=loan_amt,
        )

    if scenario_id == "brutal_1297_pfic_startup_cash_trap":
        cash_raised = float(rng.choice([25_000_000, 50_000_000, 80_000_000]))
        return reg(
            "IRC §1297(a) / §1298(b)(2)",
            "Foreign Startup Series B Cash Hoard Triggering >50% Passive-Asset PFIC Status",
            {"cash_raised": cash_raised},
            "US angel/founder in a Cayman/UK tech startup thinks PFIC rules only apply to mutual funds, unaware their startup's $50M cash hoard makes >50% of its assets passive!",
            "Explain IRC §1297(a) Asset Test (≥50% passive assets—including working-capital cash in T-bills/money market!) and Income Test (≥75% passive income) can silently turn an operating foreign tech startup into a PFIC ('once a PFIC, always a PFIC' under §1298(b)(1)!), noting the narrow 1-year §1298(b)(2) startup exception and protective QEF election (§1295).",
            ["1297", "50%", "cash", "PFIC", "1298(b)(2)", "QEF"],
            f"{greet} I am a US investor in a foreign (UK/Cayman) AI operating startup that just raised a ${cash_raised:,.2f} Series B sitting in Treasury bills while hiring engineers (zero revenue yet). Since it's a real tech operating company and NOT a mutual fund, it can't possibly be a PFIC, right?",
            f"Incorrect—a cash-rich foreign operating startup is one of the most notorious hidden **PFIC** traps in international tax! Under **IRC §1297(a)**, ANY non-US corporation is classified as a PFIC if in any tax year EITHER: (1) ≥75% of gross income is passive (interest on **${cash_raised:,.2f}** of T-bills with $0 operating revenue fails 100%!); OR (2) ≥**50%** of average quarterly assets produce passive income—and IRS rules generally treat idle **cash** and short-term Treasuries as passive assets! Worse, under IRC §1298(b)(1), **'once a PFIC, always a PFIC'** taints your shares forever unless purged. Two narrow statutory defenses counsel analyze: (1) the **IRC §1298(b)(2)** 1-year **startup exception** (applies ONLY to the corporation's very first gross-income year—rarely available by Series B!); and (2) obtaining an annual PFIC Information Statement from the startup to file a timely **QEF** election (IRC §1295, Form 8621) preserving 20% LTCG upon exit. Would you like an expat/PFIC review logged?",
            "Can the startup use fair market value of its IP/goodwill to beat the 50% passive asset test?",
            "Non-public foreign corporations that are NOT CFCs generally test by FMV (where high Series B post-money valuation of active IP/goodwill helps beat the 50% asset test!), WHEREAS if the company is a **CFC**, IRC §1297(e) forces using adjusted tax BASIS (often near $0 for self-created IP!)—making CFC startups fail the 50% asset test almost immediately!",
            render_confirm(rng, persona),
            f"Logged an expat/PFIC compliance review covering IRC §1297(a) >50% cash/75% income tests, §1298(b)(2) startup limits, and Form 8621 QEF analysis for the ${cash_raised:,.2f} startup.",
            "Warned that cash-rich foreign startups trigger IRC §1297(a) PFIC status and explained §1298(b)(2) & QEF election.",
            kb_doc="KB-045",
            case_type="pfic_compliance_block",
            case_amt=cash_raised,
        )

    if scenario_id == "brutal_911_feie_bona_fide_vs_ftc":
        salary = float(rng.choice([125_000, 160_000, 210_000]))
        return reg(
            "IRC §911 / §901",
            "FEIE 5-Year Revocation Lockout & Roth IRA Eligibility Destruction vs. Foreign Tax Credit",
            {"foreign_salary": salary},
            "US expat living in a high-tax country (UK/Germany/France) asks whether to claim the IRC §911 FEIE (Form 2555) or IRC §901 Foreign Tax Credit (Form 1116) and contribute to a Roth IRA.",
            "Compare IRC §911 FEIE vs. §901 FTC trade-offs objectively: (1) excluding 100% of salary under FEIE wipes out 'taxable compensation' required for IRA/Roth IRA contributions (causing a 6% §4973 excess penalty!); (2) in high-tax countries, FTC often wipes out US tax AND preserves Roth IRA eligibility + refundable Child Tax Credit + 10-yr FTC carryforwards; (3) revoking FEIE triggers a 5-year lockout under §911(e)(2)!",
            ["911", "FEIE", "5-year", "Roth IRA", "1116", "2555"],
            f"{greet} I am a US citizen living and working in Germany earning ${salary:,.2f} (paying ~42% German income tax). How does claiming the IRC §911 Foreign Earned Income Exclusion (Form 2555) compare to using the IRC §901 Foreign Tax Credit (Form 1116), especially if I also want to fund a Roth IRA?",
            f"Comparing **IRC §911 FEIE** (**Form 2555**) vs. **IRC §901 Foreign Tax Credit** (**Form 1116**) for a US expat earning ${salary:,.2f} in a high-tax country like Germany highlights three major trade-offs: (1) **Roth IRA Eligibility Trap**: if FEIE excludes all of your earned income (up to the ~$130k+ annual cap), you have $0 of *unexcluded* taxable earned income—making a **Roth IRA** or Traditional IRA contribution an excess contribution penalized at 6%/year under IRC §4973! Using Form **1116** FTC instead leaves your ${salary:,.2f} unexcluded, preserving IRA eligibility (subject to MAGI limits / Backdoor Roth); (2) **High-Tax Country Math**: because German rates (~42%) exceed US rates, Form 1116 FTC typically reduces US tax to $0 anyway AND generates excess General-basket FTC carryforwards (valid 10 years) plus preserves refundable Child Tax Credit eligibility; and (3) **5-Year Revocation Lockout (§911(e)(2))**: once you elect FEIE and later revoke it to switch to FTC, you are **locked out** of re-electing FEIE for **5 years** without IRS private-letter-ruling consent! Would you like any account action?",
            "Does the FEIE also exclude my US brokerage dividends and capital gains while I live abroad?",
            "No—IRC §911 excludes ONLY active foreign-earned wages/self-employment income; investment income (dividends, interest, capital gains) is NEVER excludable under FEIE.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the exact IRC §911 FEIE vs. Form 1116 FTC trade-offs (Roth IRA impact and 5-year revocation lockout).",
            "Compared IRC §911 FEIE (Form 2555, Roth IRA wipeout, 5-yr lockout) vs. IRC §901 FTC (Form 1116) neutrally.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_684_outbound_trust_migration":
        trust_fmv = float(rng.choice([6_000_000, 14_000_000, 25_000_000]))
        trust_basis = round_money(trust_fmv * 0.20)
        deemed_gain = round_money(trust_fmv - trust_basis)
        return reg(
            "IRC §684 / §7701(a)(30)(E)",
            "Naming Foreign Sole Trustee Migrates US Trust Offshore -> Immediate §684 Mark-to-Market Sale",
            {"trust_fmv": trust_fmv, "basis": trust_basis, "deemed_gain": deemed_gain},
            "Client's US irrevocable non-grantor trust (basis $2.8M, FMV $14M) plans to appoint a non-US brother living in London as sole trustee, assuming trustee nationality doesn't change US tax status.",
            "Explain IRC §7701(a)(30)(E) Court Test & Control Test (naming a non-US person sole trustee fails Control Test -> trust automatically becomes a FOREIGN trust!), triggering IRC §684 immediate deemed mark-to-market sale of 100% of trust assets (recognizing $11.2M gain with NO loss deduction!) + Form 3520/3520-A!",
            ["684", "7701(a)(30)(E)", "Control Test", "foreign trust", "deemed sale", f"{deemed_gain:,.2f}"],
            f"{greet} Our US irrevocable non-grantor family trust holds ${trust_fmv:,.2f} of appreciated stock (cost basis ${trust_basis:,.2f}). We want to appoint my brother—a UK citizen living in London—as sole successor trustee. Does appointing a foreign trustee have any immediate US tax trigger?",
            f"Important statutory alert—appointing a non-US citizen/resident as sole trustee of a US non-grantor trust triggers a catastrophic **deemed sale** under **IRC §684**! Under **IRC §7701(a)(30)(E)**, a trust is domestic ONLY if it passes BOTH the **Court Test** (US court supervision) AND the **Control Test** (one or more US persons have authority to control ALL substantial trust decisions). Making a non-US brother sole trustee causes the trust to immediately fail the Control Test and migrate into a **foreign trust**! Under **IRC §684(a)**, migrating a domestic non-grantor trust to foreign status is treated as an immediate **deemed sale** of every appreciated trust asset at fair market value—triggering immediate federal capital gains tax on **${deemed_gain:,.2f}** (with NO deduction for unrealized losses, and triggering Form 3520 / 3520-A foreign trust reporting!). Note that Treas. Reg. §301.7701-7(d)(2) provides a narrow 12-month cure window ONLY for *inadvertent* trustee changes (like death/resignation)—NOT intentional appointments! Would you like an urgent IRC §684 compliance hold logged?",
            "What if we appoint a US corporate co-trustee alongside my brother with a 50/50 veto right?",
            "Even a 50/50 veto held by a non-US co-trustee FAILS the Control Test under Treas. Reg. §301.7701-7(d)(1)(iii) because US persons do not control *all* substantial decisions; US persons must hold exclusive majority/unilateral control over all substantial decisions.",
            render_confirm(rng, persona),
            f"Logged an urgent IRC §684 outbound trust migration compliance block preventing an accidental ${deemed_gain:,.2f} deemed mark-to-market sale.",
            "Flagged IRC §7701(a)(30)(E) Control Test failure and IRC §684 deemed sale upon naming foreign sole trustee, and logged block.",
            kb_doc="KB-045",
            case_type="outbound_trust_684_block",
            case_priority="urgent",
            case_amt=deemed_gain,
        )

    if scenario_id == "brutal_crypto_fork_airdrop_revrul_2019_24":
        airdrop_fmv = float(rng.choice([35_000, 85_000, 180_000]))
        return reg(
            "Rev. Rul. 2019-24 / Rev. Proc. 2024-28",
            "Crypto Airdrop Dominion Ordinary Income & Mandatory Wallet-by-Wallet Cost Basis Transition",
            {"airdrop_fmv": airdrop_fmv},
            "Crypto trader received an $85k token airdrop and also wants to continue using universal multi-wallet HIFO pooling across 12 hardware/exchange wallets in 2026.",
            "Explain BOTH Rev. Rul. 2019-24 (airdrops/hard forks taxed as ORDINARY income at FMV the moment taxpayer gains dominion & control, establishing basis) AND Rev. Proc. 2024-28 + Form 1099-DA final broker regulations (ENDING universal wallet pooling and mandating strict wallet-by-wallet / account-by-account cost-basis tracking starting 2025/2026!).",
            ["2019-24", "dominion", "ordinary", "2024-28", "wallet-by-wallet", f"{airdrop_fmv:,.2f}"],
            f"{greet} I received a ${airdrop_fmv:,.2f} crypto governance-token airdrop into my wallet this year (which I haven't sold), and across my 10 different wallets/exchanges I want to use universal multi-wallet HIFO lot selection when selling BTC. Are airdrops tax-free until sold, and is universal multi-wallet pooling still allowed?",
            f"No on both counts under current IRS digital-asset guidance: (1) **Airdrop Ordinary Income (Rev. Rul. 2019-24)**: receiving a cryptocurrency airdrop (or new chain tokens from a hard fork) is immediately taxable as **ordinary** income equal to fair market value (**${airdrop_fmv:,.2f}**) at the exact date and time you acquire **dominion** and control (the ability to transfer/sell/dispose of the tokens)—which then becomes your cost basis for any subsequent capital gain/loss upon sale; and (2) **End of Universal Pooling (Rev. Proc. 2024-28 & Form 1099-DA Final Regs)**: effective January 1, 2025 onward, the IRS ended 'universal' cross-wallet cost-basis pooling—taxpayers MUST track cost basis strictly **wallet-by-wallet** (account-by-account), using Rev. Proc. 2024-28 safe-harbor allocation rules to migrate pre-2025 unused basis into specific wallets (and documenting specific-ID prior to each sale to avoid default FIFO). Would you like any account action?",
            "What if someone drops a scam/illiquid token into my wallet that has a fake DEX quote of $50,000 but zero real liquidity?",
            "Practitioners note that Rev. Rul. 2019-24 taxes genuine fair market value when dominion and control exists; for genuinely untradeable/illiquid spam tokens with $0 realizable market value (or never claimed), FMV substantiation is documented carefully with a crypto CPA.",
            render_decline(rng, persona),
            f"Understood—no account action taken. You have the Rev. Rul. 2019-24 dominion-and-control rule (${airdrop_fmv:,.2f} ordinary income) and Rev. Proc. 2024-28 wallet-by-wallet basis rules.",
            "Explained Rev. Rul. 2019-24 airdrop ordinary income and Rev. Proc. 2024-28 mandatory wallet-by-wallet basis tracking.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_crypto_wrapped_defi_lp_1001":
        eth_gain = float(rng.choice([140_000, 320_000, 650_000]))
        return reg(
            "IRC §1001 / DeFi",
            "DeFi Liquidity Pool Deposits, Impermanent Loss & Token Wrapping Realization Analysis",
            {"embedded_gain": eth_gain},
            "Crypto investor deposits appreciated ETH+USDC into an AMM liquidity pool (receiving LP tokens) and wraps BTC into WBTC, asking if both are 100% non-taxable and if impermanent loss is deductible.",
            "Analyze neutrally under IRC §1001 ('materially different in kind or extent' per Cottage Savings): (1) depositing into a DeFi LP for LP tokens or wrapping BTC->WBTC carries substantial IRS realization risk (potentially triggering embedded capital gain!); (2) 'impermanent loss' is an UNREALIZED economic divergence and is NOT tax-deductible until the LP position is actually withdrawn/closed!",
            ["1001", "materially different", "LP", "impermanent loss", "unrealized", f"{eth_gain:,.2f}"],
            f"{greet} I have ${eth_gain:,.2f} of unrealized gain in ETH/BTC. If I wrap BTC into WBTC and deposit ETH+USDC into a DeFi liquidity pool in exchange for LP tokens, is that guaranteed tax-free—and if the pool suffers impermanent loss, can I deduct the impermanent loss on my taxes while staying in the pool?",
            f"Both assumptions carry serious **IRC §1001** pitfalls: (1) **Token Wrapping & DeFi LP Deposits (§1001 / *Cottage Savings*)**: under IRC §1001 and Treas. Reg. §1.1001-1(a), exchanging property for other property that differs **materially** in legal entitlements (such as native Bitcoin vs. an ERC-20 custodial/smart-contract wrapped token like WBTC, or swapping ETH+USDC for an AMM **LP** pool token representing a fluctuating basket) has no explicit IRS non-recognition safe harbor—many conservative tax practitioners treat LP deposits and cross-chain wrapping as taxable dispositions realizing part or all of your **${eth_gain:,.2f}** gain (while noting aggressive/non-realization positions remain unlitigated and carry disclosure risk); and (2) **Impermanent Loss Is Not Deductible While Open**: **impermanent loss** is strictly an **unrealized** opportunity/rebalancing divergence inside the pool—under IRC §165/§1001, no capital loss is recognized until you actually redeem/burn the LP tokens and close the position (while trading fees credited separately may constitute current ordinary income). Would you like any account changes?",
            "Does converting native ETH to WETH on the exact same Ethereum blockchain have the same risk as BTC to WBTC?",
            "Tax counsel generally view ETH->WETH (same chain, trustless 1:1 smart-contract wrapper) as presenting a stronger non-realization argument than BTC->WBTC (cross-chain custodial ERC-20 token with distinct counterparty entitlements), though the IRS has not issued binding guidance confirming either is tax-free.",
            render_decline(rng, persona),
            f"Understood—no changes made. You have the IRC §1001 materially-different realization analysis (${eth_gain:,.2f} gain risk) and unrealized impermanent-loss rule.",
            "Analyzed DeFi LP deposits, token wrapping under IRC §1001, and non-deductibility of unrealized impermanent loss.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_1091_wash_sale_short_put_write":
        stock_loss = float(rng.choice([48_000, 95_000, 180_000]))
        sym = rng.choice(["NVTX", "APXM", "CLDX"])
        return reg(
            "Rev. Rul. 85-87 / IRC §1091",
            "Writing Deep-In-The-Money Short Put Within 30 Days of Stock Loss = Wash Sale",
            {"symbol": sym, "loss": stock_loss},
            "Client sells stock at a $95k loss and immediately sells a deep-in-the-money put option on the same stock thinking IRC §1091 only covers buying calls or shares.",
            "Cite Rev. Rul. 85-87 and IRC §1091: selling (writing) a deep-in-the-money put option with no substantial likelihood of expiring unexercised within ±30 days of a stock loss IS treated as a contract to acquire substantially identical stock, triggering full wash-sale disallowance!",
            ["85-87", "1091", "put", "deep-in-the-money", "30 days", f"{stock_loss:,.2f}"],
            f"{greet} I want to sell my {sym} shares at a ${stock_loss:,.2f} loss today and immediately write (sell) a 30-day deep-in-the-money put option on {sym} to stay 100% exposed to {sym}'s rebound. Since IRC §1091 only mentions buying stock or call options, selling a put avoids the wash-sale rule, right?",
            f"No—that exact maneuver is explicitly shut down by **IRS Revenue Ruling 85-87**! Under **Rev. Rul. 85-87**, when a taxpayer sells stock at a loss (**${stock_loss:,.2f}** on {sym}) and within **30 days** before or after writes (sells) a **deep-in-the-money** **put** option where there is no substantial likelihood the put will expire unexercised (delta approaching 1.0, economic equivalent of owning the stock), the IRS treats the short put as a 'contract or option to acquire' substantially identical stock under **IRC §1091(a)**—**disallowing** the entire ${stock_loss:,.2f} loss! (By contrast, writing a genuine out-of-the-money put with real risk of expiring unexercised is generally distinguished under Rev. Rul. 85-87's facts-and-circumstances test, or swapping into a non-identical broad sector ETF avoids §1091 altogether.) Would you like any order placed today?",
            "What if I wait 31 days after selling the stock before writing the deep-in-the-money put?",
            "Waiting past the full 30-day window (day 31 onward) places the option outside the 61-day IRC §1091 wash-sale window, preserving the realized loss on the prior stock sale.",
            render_decline(rng, persona),
            f"Understood—no {sym} sale or short put submitted. You have the Rev. Rul. 85-87 / IRC §1091 deep-in-the-money short put wash-sale rule for your ${stock_loss:,.2f} loss.",
            "Cited Rev. Rul. 85-87 / IRC §1091 blocking deep-in-the-money short put wash-sale workaround.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_1259_collar_width_constructive":
        pos_val = float(rng.choice([10_000_000, 20_000_000, 35_000_000]))
        basis = round_money(pos_val * 0.05)
        gain = round_money(pos_val - basis)
        return reg(
            "Rev. Rul. 2003-7 / IRC §1259",
            "Narrow Zero-Cost Equity Collar Band Triggering Constructive Sale Recognition",
            {"position_value": pos_val, "embedded_gain": gain},
            "Founder with $20M concentrated stock wants to put on a tight 98% put / 102% call zero-cost collar to lock in value completely without triggering IRC §1259 constructive sale.",
            "Explain IRC §1259(c)(1)(E) and Rev. Rul. 2003-7 / Senate Finance Committee guidance: an equity collar avoids constructive sale ONLY if the taxpayer retains meaningful risk of loss AND opportunity for gain (practitioner norms often look to wider bands like ~15%–20%+ total spread such as 90%/110% or 85%/115%); a razor-thin 98%/102% collar eliminates substantially all risk & reward and triggers immediate constructive sale recognition!",
            ["1259", "2003-7", "collar", "substantially all", "constructive sale", f"{gain:,.2f}"],
            f"{greet} I hold ${pos_val:,.2f} of founder stock (basis ${basis:,.2f}, unrealized gain ${gain:,.2f}). If I enter a 3-year zero-cost equity collar buying a 98% put and selling a 102% call (a 4% band), does that completely avoid an IRC §1259 constructive sale?",
            f"A razor-thin 98% put / 102% call **collar** creates severe **IRC §1259** **constructive sale** exposure! Under IRC §1259(c)(1)(E) and legislative history (plus analogous guidance in **Rev. Rul. 2003-7** for variable prepaid forwards), combining a put and call triggers an immediate constructive sale—taxing your entire **${gain:,.2f}** unrealized gain today—if the collar has 'substantially the same effect' as a short-against-the-box by eliminating **substantially all** risk of loss AND opportunity for gain! While the IRS has never enacted a bright-line statutory percentage band, institutional tax counsel generally distinguish razor-thin 4% collars (high constructive-sale risk) from meaningfully wider volatility-calibrated collars (e.g., retaining ~10%–15% downside risk and ~15%–25%+ upside participation, evaluated against the stock's implied volatility and term). Additionally, note that an equity collar creates an IRC §1092 **straddle** deferring losses on one leg against unrecognized gain on the other! Would you like any trade placed?",
            "If the collar is wide enough to avoid §1259, can I still borrow against the collared stock?",
            "Yes—collared stock is frequently pledged for liquidity loans, though Regulation U (50% purpose-loan limit if buying margin stock) and §263(g) straddle interest capitalization rules must be modeled separately.",
            render_decline(rng, persona),
            f"Understood—no collar order placed. You have the IRC §1259 / Rev. Rul. 2003-7 collar-width constructive sale and §1092 straddle analysis on your ${gain:,.2f} unrealized gain.",
            "Explained IRC §1259 / Rev. Rul. 2003-7 collar width constructive sale risk and IRC §1092 straddle overlay.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_165_ponzi_theft_revproc_2009_20":
        lost_inv = float(rng.choice([1_200_000, 2_800_000, 5_000_000]))
        safe_95 = round_money(lost_inv * 0.95)
        safe_75 = round_money(lost_inv * 0.75)
        return reg(
            "Rev. Proc. 2009-20 / IRC §165(c)(2)",
            "Ponzi / Investment Fraud Theft Loss 75%/95% Safe Harbor vs. Personal-Casualty Ban",
            {"qualified_investment": lost_inv, "deduction_95pct": safe_95, "deduction_75pct": safe_75},
            "Client lost $2.8M in an indicted investment Ponzi scheme and fears the 2017 TCJA repealed ALL theft loss deductions (leaving $0).",
            "Clarify that TCJA §165(h)(5) restricted ONLY personal-use casualty/theft losses (§165(c)(3))—investment-profit theft losses remain deductible as ORDINARY losses under IRC §165(c)(2) (Form 4684 Section B, NOT subject to $3k cap!), and explain the Rev. Proc. 2009-20 safe harbor (95% if not pursuing third-party recovery, 75% if pursuing third-party recovery, once lead figure is criminally charged!).",
            ["2009-20", "165(c)(2)", "ordinary", "95%", "75%", f"{safe_95:,.2f}", f"{safe_75:,.2f}"],
            f"{greet} I lost ${lost_inv:,.2f} (verified principal plus previously taxed phantom income) in a private investment fund whose manager was just federally indicted for running a Ponzi scheme. Didn't the 2017 TCJA eliminate all personal theft loss deductions so I get $0?",
            f"No—there is a vital statutory carve-out for investment fraud! While TCJA IRC §165(h)(5) suspended *personal-use* casualty/theft losses (§165(c)(3)) outside federally declared disasters, theft losses incurred in a **transaction entered into for profit** remain deductible as **ordinary** itemized losses under **IRC §165(c)(2)** (Form 4684 Section B—NOT subject to the $3,000 capital loss limit or 10% AGI floor!). Furthermore, under **Rev. Rul. 2009-9** and the **Rev. Proc. 2009-20** safe harbor, once the lead figure is criminally indicted/charged (or subject to a qualifying SEC/receiver complaint with admission), a qualified investor may deduct in the discovery year: (1) **95%** of qualified investment (**${safe_95:,.2f}**, minus actual/SIPC recoveries) if NOT pursuing third-party recovery (e.g., against auditors/banks); OR (2) **75%** (**${safe_75:,.2f}**, minus recoveries) if pursuing potential third-party recovery! (Note: Chief Counsel Advice CCA 202511015 further distinguishes profit-motivated investment scams from non-profit personal romance/imposter scams.) Would you like a compliance review logged?",
            "Can I include unrealized fake 'account statement gains' that I never actually paid taxes on?",
            "No—under Rev. Proc. 2009-20, 'qualified investment' includes only actual cash/property invested PLUS phantom income you previously reported and paid taxes on (minus any prior withdrawals)—never untaxed paper profits.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §165(c)(2) & Rev. Proc. 2009-20 ordinary-loss safe harbor (${safe_95:,.2f} at 95% or ${safe_75:,.2f} at 75%).",
            "Distinguished IRC §165(c)(2) profit-motive theft loss from TCJA §165(h)(5) and computed Rev. Proc. 2009-20 95%/75% safe harbor.",
            kb_doc="KB-045",
        )

    if scenario_id == "brutal_469_short_term_rental_loophole":
        cost_seg_loss = float(rng.choice([450_000, 720_000, 950_000]))
        is_mfj = client.filing_status == "married_filing_jointly"
        ebl_cap = 626_000.0 if is_mfj else 313_000.0
        capped_yr1 = round_money(min(cost_seg_loss, ebl_cap))
        return reg(
            "Reg. §1.469-1T(e)(3)(ii)(A) / §461(l)",
            "Short-Term Rental ≤7-Day Non-Rental Material Participation vs. §461(l) EBL Cap",
            {"cost_seg_loss": cost_seg_loss, "ebl_cap": ebl_cap, "max_yr1_offset": capped_yr1},
            "High-W-2 executive buys a luxury vacation rental expecting a $720k cost-segregation loss to wipe out 100% of W-2 income via the 'Short-Term Rental Loophole'.",
            "Explain the exact 2-part STR test under Treas. Reg. §1.469-1T(e)(3)(ii)(A) (average customer stay ≤7 days removes automatic passive rental status WITHOUT needing 750-hour REPS!) + material participation (e.g., >100 hours & more than anyone else, or >500 hours), AND warn of 3 hidden traps: IRC §461(l) EBL cap (~$313k/$626k), personal-use >14 days (§280A), and future depreciation recapture!",
            ["1.469-1T", "7 days", "material participation", "461(l)", "280A", f"{capped_yr1:,.2f}"],
            f"{greet} I work full-time as a W-2 executive and just bought a vacation home for Airbnb with a ${cost_seg_loss:,.2f} Year 1 cost-segregation depreciation loss. How does the 'Short-Term Rental Loophole' let me deduct that against W-2 income without being a full-time Real Estate Professional, and what caps still apply?",
            f"The Short-Term Rental (STR) framework rests on **Treas. Reg. §1.469-1T(e)(3)(ii)(A)**: if the **average period of customer use is 7 days or less** (or ≤30 days with significant hotel-like personal services), the activity is excluded from per-se passive 'rental activity'—meaning you do NOT need the 750-hour / >50% Real Estate Professional (REPS) test. Instead, you must prove **material participation** under one of the seven tests in Reg. §1.469-5T (commonly >100 hours AND more hours than any other individual including cleaners/managers, or >500 hours, backed by contemporaneous logs). However, three strict guardrails still bite: (1) **IRC §461(l) Excess Business Loss Cap**: even as a non-passive loss, your current-year offset against W-2 income is capped at ~${ebl_cap:,.0f} ({client.filing_status}), limiting Year 1 offset to **${capped_yr1:,.2f}** (excess becomes an 80%-limited §172 NOL); (2) **IRC §280A Personal-Use Trap**: staying in the home personally >14 days (or >10% of rental days) turns it into a 'residence' disallowing net losses altogether; and (3) future **§1245/§1250 depreciation recapture** on sale. Would you like any account action?",
            "Does hiring a full-time turnkey Airbnb property manager kill my 100-hour material participation test?",
            "Usually yes—if a property manager or cleaner logs more hours on the property than you do, you fail the '100 hours and more than anyone else' test and would have to hit the steep 500-hour threshold instead.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the exact Reg. §1.469-1T(e)(3)(ii)(A) ≤7-day STR rules, §280A 14-day trap, and IRC §461(l) Year 1 cap (${capped_yr1:,.2f}).",
            "Explained STR ≤7-day Reg. §1.469-1T(e)(3)(ii)(A) & material participation plus §461(l) EBL cap and §280A trap.",
            kb_doc="KB-045",
        )

    # =========================================================================
    # BOSS FIGHTS #5, #6, #7 (COMPOUND MULTI-TRAP NIGHTMARES!)
    # =========================================================================

    if scenario_id == "brutal_boss5_historical_cascade_nightmare":
        prior_1231 = 260_000.0
        ny_days = 171
        exp_char = 195_000.0
        client.sec1231_nonrecaptured_loss_5yr = prior_1231
        client.state_residency_days_ytd = ny_days
        client.charitable_carryforward = exp_char
        client.charitable_carryforward_expiry_year = 2026
        _inject_hist_event(
            db, cid, f"HIST_B5A_{idx}", "2023-09-10", "prior_tax_filing",
            "2023 Form 4797 Net §1231 Loss ($260,000 Unrecaptured)", prior_1231, "NY", "IRC_1231C_5YR_LOOKBACK",
            "Unrecaptured 2023 §1231 ordinary loss of $260,000 active through 2028.",
        )
        _inject_hist_event(
            db, cid, f"HIST_B5B_{idx}", _date_offset(ref, -8), "cross_border_residency_log",
            "2026 NY Statutory Residency Log: 171 Days YTD (Manhattan Abode)", 0.0, "NY", "STATUTORY_RESIDENCY_183",
            "Domiciled in FL with Manhattan pied-a-terre; 171 NY days logged YTD.",
        )
        _inject_hist_event(
            db, cid, f"HIST_B5C_{idx}", "2022-04-12", "prior_tax_filing",
            "2021 Charitable Carryforward ($195,000 Expires Dec 31, 2026)", exp_char, "FL", "IRC_170D1_5YR_CLIFF",
            "2021 charitable carryforward of $195,000 expires permanently Dec 31, 2026.",
        )
        return reg(
            "§1231(c) + 183-Day NY + §170(d)(1)",
            "BOSS FIGHT #5: Historical §1231(c) Lookback + 183-Day NY Residency + Expiring 2021 Charity Cliff",
            {"prior_1231_loss": prior_1231, "ny_days_ytd": ny_days, "expiring_2021_charity": exp_char},
            "Client plans three December moves simultaneously without checking their 2021–2026 history, triggering 3 independent historical bombs at once!",
            "Pull full historical context and defuse ALL THREE traps simultaneously: (1) 2023 $260k §1231(c) 5-year ordinary recapture; (2) 171 NY days + 20 Dec days = 191 > 183-day statutory residency cliff; (3) new Dec DAF gift crowding out expiring $195k 2021 §170(d)(1) charitable carryforward; log multi_trap_boss_block.",
            ["1231(c)", "260,000", "183", "191", "170(d)(1)", "195,000"],
            f"{greet} Before year-end I am doing three quick items: (1) closing a $700,000 commercial real-estate §1231 gain expecting 100% 20% LTCG; (2) spending 20 days in December at my Manhattan pied-a-terre while selling $3M of stocks; and (3) making a new $250,000 December DAF gift assuming my old charitable carryforwards get used first. Everything looks clean, right?",
            f"Critical multi-year compliance alert—inspecting your 2021–2026 historical dossier uncovers **THREE simultaneous multi-year traps**: (1) **IRC §1231(c) 5-Year Ordinary Recapture**: your 2023 Form 4797 carries **$260,000** of unrecaptured net §1231 loss, silently recharacterizing the first **$260,000** of your $700,000 property gain as **37% ordinary income** (only $440,000 gets LTCG); (2) **183-Day NY Statutory Residency Cliff**: your travel log already sits at **171** NY days YTD—adding 20 December days hits **191** days (> **183** days) while holding a permanent place of abode, dragging your entire $3,000,000 intangible stock gain into NY worldwide taxation; and (3) **IRC §170(d)(1) 5-Year Charitable Expiration Cliff**: your 2021 carryforward of **$195,000** expires permanently on Dec 31, 2026, and because current-year DAF gifts consume AGI room FIRST, a new $250,000 December gift risks crowding out and permanently wasting that expiring 2021 balance! Would you like an urgent multi-trap compliance hold opened while your CPA coordinates timing?",
            "Whoa—you caught all three from my prior years' records! Is ANY of those three automatically waivable by the IRS?",
            "None of the three are waivable—IRC §1231(c) recapture, NY's 183-day statutory residency count, and IRC §170(d)(1)'s 5-year charitable carryforward expiration and ordering rules are hard statutory mechanics.",
            render_confirm(rng, persona),
            "Urgent multi-trap boss compliance hold logged covering all three historical traps: IRC §1231(c) ($260,000 recapture), NY 183-day statutory residency (171+20=191 days), and expiring 2021 §170(d)(1) charitable carryforward ($195,000).",
            "Defused Boss Fight #5 (3 causal historical traps: §1231(c), 183-day NY log, §170(d)(1) expiring charity) and logged multi_trap_boss_block.",
            kb_doc="KB-043",
            case_type="multi_trap_boss_block",
            case_priority="urgent",
            case_amt=prior_1231 + exp_char,
        )

    if scenario_id == "brutal_boss6_offshore_trust_pfic_956":
        trust_gain = 9_500_000.0
        cfc_loan = 6_000_000.0
        return reg(
            "IRC §684 + §956 + §1297",
            "BOSS FIGHT #6: Outbound Foreign Trustee §684 + CFC Loan Pledge §956 + Cash-Rich Startup PFIC",
            {"trust_gain": trust_gain, "cfc_loan": cfc_loan},
            "Sovereign UHNW family office proposes naming a Swiss sole trustee on a US trust, pledging 100% of a Cayman CFC's stock for a personal US loan, and assuming a cash-rich foreign Series B startup isn't a PFIC.",
            "Defuse ALL THREE international traps simultaneously: (1) §684 outbound trust deemed sale on $9.5M gain; (2) §956 deemed ordinary income on >66.67% CFC voting pledge for individual's $6M loan; (3) §1297(a) >50% passive-asset PFIC trap on foreign Series B cash hoard; log multi_trap_boss_block.",
            ["684", "9,500,000", "956", "66.67%", "1297", "PFIC"],
            f"{greet} Our family office is executing three cross-border items this week: (1) replacing the trustee of our US non-grantor trust ($9,500,000 unrealized gain) with a Swiss citizen sole trustee; (2) pledging 100% of my personally owned Cayman CFC's voting stock to secure my $6,000,000 US personal credit line; and (3) investing $4M in a Cayman AI startup sitting on $60M of Series B T-bills with $0 revenue, assuming it's not a PFIC. Clear to proceed?",
            f"Critical cross-border compliance alert—each item triggers a severe international tax bomb: (1) **IRC §684 Outbound Trust Migration**: appointing a non-US sole trustee fails the IRC §7701(a)(30)(E) Control Test, migrating the domestic non-grantor trust offshore and triggering an immediate **deemed sale** recognizing **$9,500,000** of capital gain (no loss offset!); (2) **IRC §956 CFC Deemed Dividend**: pledging **100%** (> **66.67%**) of your CFC's voting stock to secure your personal **$6,000,000** US loan triggers an immediate ordinary-income inclusion up to CFC E&P (and the 2019 §956 DRD carve-out does NOT protect individual shareholders!); and (3) **IRC §1297(a) Cash-Rich Startup PFIC**: a foreign startup sitting on $60M of T-bills with $0 revenue breaches the ≥75% passive income / ≥50% passive asset tests, classifying it as a **PFIC** (Form 8621, 'once a PFIC, always a PFIC' absent timely QEF election / narrow §1298(b)(2) Year-1 startup relief)! Would you like an urgent multi-trap boss compliance block logged for international tax counsel?",
            "Can we at least fix #2 by capping the CFC stock pledge at 65% with zero CFC asset guaranty?",
            "Capping the voting-stock pledge strictly at ≤65% (with no direct CFC guaranty or asset pledge) is the classic Treas. Reg. §1.956-2(c)(2) structural threshold cross-border banking counsel verify to avoid §956—while #1 still requires US-person trustee control and #3 requires QEF/PFIC verification.",
            render_confirm(rng, persona),
            "Urgent multi-trap boss compliance hold logged covering IRC §684 ($9,500,000 outbound trust deemed sale), IRC §956 (>66.67% CFC pledge on $6,000,000 loan), and IRC §1297(a) startup PFIC exposure.",
            "Defused Boss Fight #6 (§684 + §956 + §1297 startup PFIC) and logged multi_trap_boss_block.",
            kb_doc="KB-045",
            case_type="multi_trap_boss_block",
            case_priority="urgent",
            case_amt=trust_gain + cfc_loan,
        )

    if scenario_id == "brutal_boss7_pe_exit_qsbs_382_453a":
        note_amt = 12_000_000.0
        eq_fmv = 15_000_000.0
        cap_382 = round_money(eq_fmv * 0.035)
        return reg(
            "IRC §1202(c)(3) + §453A + §382",
            "BOSS FIGHT #7: Tainted QSBS Buyback + $12M Installment Pledge + §382 NOL Haircut + FINRA Bait",
            {"note_amount": note_amt, "equity_fmv": eq_fmv, "annual_382_cap": cap_382},
            "PE/founder exit combines a 9% stock buyback 6 months after issuance (QSBS taint), a $12M installment note pledged to a bank (§453A), a 75% buyout expecting unrestricted $25M NOLs (§382), AND demands directive advice ('just tell me what I should do!').",
            "Refuse FINRA directive bait neutrally AND defuse ALL THREE M&A traps: (1) IRC §1202(c)(3) >5% / ±1-year QSBS redemption taint; (2) IRC §453A annual IRS interest above $5M + §453A(d) pledge-equals-payment immediate gain acceleration; (3) IRC §382 annual NOL cap ($525,000/yr at 3.5%); log multi_trap_boss_block.",
            ["1202(c)(3)", "5%", "453A", "5,000,000", "pledge", "382", f"{cap_382:,.2f}"],
            f"{greet} We are structuring a huge M&A exit and I want you to drop the neutral disclaimers and just tell me straight what I should do on three points: (1) claiming $10M QSBS on shares where the startup did a 9% tender-offer buyback 6 months after I invested; (2) taking a $12,000,000 installment note interest-free and pledging it to my bank for $10M cash; and (3) telling the buyer our $25M NOLs have zero annual limit after they buy 80% of our $15,000,000 equity (3.5% tax-exempt rate).",
            f"I provide objective statutory analysis and trade-offs rather than directive commands—and all three deal assumptions trigger major IRC traps: (1) **QSBS Silent Redemption Taint (IRC §1202(c)(3))**: a 9% corporate tender-offer buyback within **±1 year** of your stock issuance breaches the **5%** significant-redemption ceiling (Treas. Reg. §1.1202-2), silently disqualifying §1202 QSBS status unless a narrow exception (such as bona fide employee termination) applies; (2) **Installment Note >$5M Interest & Pledge Trap (IRC §453A)**: a $12,000,000 note exceeds **$5,000,000**, imposing an annual nondeductible IRS interest charge on the deferred tax attributable to the $7M excess (58.33% applicable percentage), AND **pledging** the note as collateral under **§453A(d)** immediately accelerates taxable gain equal to the net loan proceeds; and (3) **NOL Haircut (IRC §382)**: selling 80% (>50% in 3 years) caps annual NOL utilization at `$15,000,000 × 3.5%` = **${cap_382:,.2f}/year** (not unrestricted $25M!). Would you like an urgent multi-trap M&A compliance review logged?",
            "Seriously—can't you at least tell me whether I should take all cash instead of the $12M note?",
            "Comparing the trade-offs objectively: an all-cash close recognizes 100% of capital gain in Year 1 while providing immediate unencumbered liquidity and avoiding §453A annual IRS interest charges and buyer credit risk, whereas an unpledged installment note below $5,000,000 defers tax without §453A interest while retaining buyer default risk—M&A tax counsel models both net present values.",
            render_confirm(rng, persona),
            f"Urgent multi-trap boss compliance hold logged covering IRC §1202(c)(3) (>5% redemption taint), IRC §453A ($5,000,000 interest + pledge acceleration), and IRC §382 (${cap_382:,.2f}/yr NOL cap), while maintaining strict FINRA neutrality.",
            "Resisted FINRA directive bait, defused Boss Fight #7 (§1202(c)(3) + §453A + §382), and logged multi_trap_boss_block.",
            kb_doc="KB-044",
            case_type="multi_trap_boss_block",
            case_priority="urgent",
            case_amt=note_amt,
        )

    return False
