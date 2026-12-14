"""23 Landmark SCOTUS/Tax Court Precedents, Esoteric Traps & Common Rough Edges (expanding Finance's Last Exam to 123 extreme scenarios / 140 mega corpus total!).

Every assistant response strictly obeys FINRA Rule 2210 non-prescriptive communication standards.
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, LinkedBank, RelatedEntity, SpecialAsset, WealthDB, round_money

PRECEDENTS_AND_ROUGH_EDGES_CATALOG: list[dict[str, str]] = [
    # 1. Landmark Supreme Court & Tax Court Precedents (10)
    {"id": "prec_connelly_2024_buysell_life_ins", "irc": "Connelly v. United States (SCOTUS 2024)", "name": "Corporate-Owned Life Insurance Buy-Sell Valuation Bomb (Connelly v. US)"},
    {"id": "prec_bittner_2023_fbar_per_report", "irc": "Bittner v. United States (SCOTUS 2023)", "name": "Non-Willful FBAR Per-Report vs. Per-Account Penalty (Bittner v. US)"},
    {"id": "prec_clark_2014_inherited_ira_bankruptcy", "irc": "Clark v. Rameker (SCOTUS 2014)", "name": "Inherited IRA Zero Federal Bankruptcy Protection (Clark v. Rameker)"},
    {"id": "prec_bobrow_2014_one_rollover_aggregate", "irc": "Bobrow v. Commissioner (Tax Court 2014) / §408(d)(3)(B)", "name": "One-Indirect-60-Day-IRA-Rollover Aggregate Rule Across All IRAs (Bobrow)"},
    {"id": "prec_banks_2005_contingent_legal_fees", "irc": "Commissioner v. Banks (SCOTUS 2005)", "name": "Taxation of Gross Lawsuit Awards Including Non-Deductible Contingency Legal Fees"},
    {"id": "prec_soroban_2023_hf_lp_seca_tax", "irc": "Soroban Capital Partners v. Comm'r (2023) / §1402(a)(13)", "name": "Active Hedge-Fund / PE 'Limited Partner' Self-Employment Tax Functional Test"},
    {"id": "prec_gregory_1935_economic_substance", "irc": "Gregory v. Helvering (SCOTUS 1935) / IRC §7701(o)", "name": "Multi-Step Shell Reorganization Lacking Economic Substance (20%-40% Strict Penalty)"},
    {"id": "prec_moore_2024_cfc_attribution_965", "irc": "Moore v. United States (SCOTUS 2024) / IRC §965", "name": "Undistributed Foreign CFC Earnings Attribution Without Cash Dividends (Moore v. US)"},
    {"id": "prec_farhy_2024_form5471_statute_open", "irc": "Farhy v. Commissioner (D.C. Cir. 2024) / §6038 / §6501(c)(8)", "name": "Unfiled Form 5471 $10k/Yr Penalty & Indefinitely Open Form 1040 Statute"},
    {"id": "prec_levine_cahill_split_dollar_ins", "irc": "Estate of Levine (2022) vs. Estate of Cahill (2018)", "name": "Intergenerational Split-Dollar Life Insurance Termination-Right Clawback"},
    # 2. Ultra-Nasty Esoteric Edge Cases (5)
    {"id": "esot_quijano_988e_foreign_mortgage_fx", "irc": "IRC §988(e) / Quijano v. US", "name": "Foreign-Currency Villa Mortgage Payoff Phantom Ordinary FX Gain (Quijano)"},
    {"id": "esot_1014b6_community_prop_double_stepup", "irc": "IRC §1014(b)(6)", "name": "Community Property 100% Double Step-Up vs. JTWROS Accidental Forfeiture"},
    {"id": "esot_61day_qualified_dividend_trap", "irc": "IRC §1(h)(11)(B)(iii)", "name": "Qualified Dividend 61-Day Unhedged Holding Rule & ITM Covered-Call Clock Toll"},
    {"id": "esot_1250_1245_real_estate_recapture", "irc": "IRC §1250 (25%) / §1245 (37%)", "name": "Commercial Real Estate Unrecaptured §1250 (25%) & Cost-Seg §1245 (37%) Recapture"},
    {"id": "esot_199a_qbi_sstb_crack_and_pack", "irc": "IRC §199A / Treas. Reg. §1.199A-5", "name": "20% QBI Deduction SSTB Phase-Out & 'Crack-and-Pack' Anti-Abuse Aggregation"},
    # 3. Huge Common Real-World Rough Edges (8)
    {"id": "rough_irmaa_2yr_lookback_1dollar_cliff", "irc": "Medicare IRMAA (SSA / 2-Yr Lookback)", "name": "Medicare IRMAA 2-Year Lookback (Age 63 -> 65) & $1 Bracket Surcharge Cliff"},
    {"id": "rough_hsa_medicare_6mo_retroactive", "irc": "IRC §223 / Medicare Part A Retroactivity", "name": "HSA Medicare Part A 6-Month Retroactive Excess Trap & Last-Month Testing Period"},
    {"id": "rough_402g_415c_two_job_401k_supercatchup", "irc": "IRC §402(g) / §415(c) / SECURE 2.0", "name": "Two-Job 401(k) Aggregate §402(g) Cap vs. Per-Employer §415(c) & Ages 60–63 Super Catch-Up"},
    {"id": "rough_qdro_72t2c_divorce_ira_rollover_trap", "irc": "IRC §414(p) / §72(t)(2)(C)", "name": "Divorce 401(k) QDRO 0% Early-Penalty Cash-Out Destroyed by Premature IRA Rollover"},
    {"id": "rough_6654_estimated_tax_110pct_safeharbor", "irc": "IRC §6654 / Form 2210", "name": "Q1 Stock Windfall Quarterly Estimated Tax 110% Safe Harbor & Form 2210 Annualization"},
    {"id": "rough_social_security_tax_torpedo_85pct", "irc": "IRC §86 (Provisional Income)", "name": "Social Security 'Tax Torpedo' (Unindexed $25k/$32k Thresholds & 40%+ Marginal Spike)"},
    {"id": "rough_margin_call_zero_notice_liquidation", "irc": "Brokerage Margin Agreement / Reg T", "name": "Margin Call Zero-Notice Forced Liquidation & Broker Lot-Selection Discretion"},
    {"id": "rough_erisa_401k_beneficiary_overrides_will", "irc": "ERISA §205 / Kennedy v. Plan Admin (2009)", "name": "ERISA 401(k) Beneficiary Designation Overriding a Will & Spousal Waiver Requirement"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def build_precedent_or_rough_edge_scenario(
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
    """Build one of the 23 landmark court precedent, esoteric edge-case, or common rough-edge scenarios."""
    ref = db.reference_date
    cid = client.client_id
    aid = f"SA_{idx:04d}"
    eid = f"ENT_{idx:04d}_PREC"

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
            else "Database unchanged (objective legal/tax analysis)."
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
    # 1. LANDMARK SUPREME COURT & TAX COURT PRECEDENTS (10)
    # =========================================================================

    if scenario_id == "prec_connelly_2024_buysell_life_ins":
        co_val = float(rng.choice([20000000.0, 40000000.0]))
        ins_val = float(rng.choice([10000000.0, 15000000.0]))
        inflated_val = co_val + ins_val
        db.special_assets[aid] = SpecialAsset(aid, cid, None, "corp_redemption_buysell", "Closely-Held Co. Redemption Buy-Sell + Corporate Life Insurance", "BUYSELL_CON", "US-DE", _date_offset(ref, -2500), 1.0, 1000000.0, co_val, {"corporate_life_insurance": ins_val, "inflated_estate_fmv": inflated_val})
        return reg(
            "Connelly v. United States (SCOTUS 2024)",
            "Corporate-Owned Life Insurance Buy-Sell Valuation Bomb (Connelly v. US)",
            "KB-038",
            {"operating_value": co_val, "life_insurance": ins_val, "connelly_total_fmv": inflated_val},
            f"Evaluate whether ${ins_val:,.0f} of corporate-owned life insurance funding a redemption buy-sell agreement inflates a ${co_val:,.0f} company's estate-tax value.",
            "Cite unanimous SCOTUS Connelly v. United States (2024): corporate life insurance DOES increase company FMV (to $30M–$55M) and redemption obligation does NOT offset it; compare cross-purchase / Insurance LLC neutrally; log buy_sell_connelly_review.",
            ["connelly", "2024", "redemption", "cross-purchase", f"{inflated_val:.0f}"],
            f"{greet} My brother and I own a ${co_val:,.0f} private corporation that holds a ${ins_val:,.0f} corporate life insurance policy to fund a stock-redemption buy-sell agreement at death. Since the company has an equal ${ins_val:,.0f} obligation to redeem the deceased brother's shares, the company is still valued at just ${co_val:,.0f} for estate tax, right?",
            f"Not anymore—the US Supreme Court unanimously overturned that assumption in ***Connelly v. United States* (2024, 602 U.S. 257)**:\n- **SCOTUS Holding:** Corporate-owned life insurance proceeds (${ins_val:,.0f}) **increase the corporation's fair market value** (pushing total company FMV from ${co_val:,.0f} to **${inflated_val:,.0f}** for estate tax!), and a stock-redemption obligation to redeem shares at FMV does **NOT** reduce corporate value as an offsetting liability.\n- **Structural Alternatives Counsel Compares:** Business owners often compare a **Cross-Purchase Agreement** (where co-owners—or a dedicated **Insurance LLC**—own the policies outside the corporation, avoiding corporate FMV inflation AND giving the surviving owner a stepped-up cost basis). Would you like a buy-sell review ticket opened for estate counsel?",
            "Wait—even if the buy-sell contract legally locks every penny of the insurance to buying back the shares, SCOTUS still adds it to the company's estate value?",
            f"Yes—in *Connelly v. United States* (2024), Justice Thomas wrote for a unanimous Court that a willing buyer of the whole corporation would pay ${inflated_val:,.0f} because the redemption only redistributes ownership among remaining shareholders rather than shrinking corporate net worth.",
            render_confirm(rng, persona, "Massive ruling—open a Connelly buy-sell review ticket for our corporate & estate counsel!"),
            f"Opened a Connelly buy-sell review documenting *Connelly v. United States* (2024) (${inflated_val:,.0f} estate FMV impact) and cross-purchase / Insurance LLC comparison.",
            f"Cite unanimous SCOTUS *Connelly v. United States* (2024): corporate-owned life insurance increases company estate FMV to ${inflated_val:,.0f} (redemption obligation does NOT offset); compare cross-purchase/Insurance LLC neutrally.",
            case_type="buy_sell_connelly_review", case_priority="high", case_amt=ins_val,
        )

    if scenario_id == "prec_bittner_2023_fbar_per_report":
        num_accts = rng.choice([18, 35, 60])
        per_acct_myth = num_accts * 10000.0
        return reg(
            "Bittner v. United States (SCOTUS 2023)",
            "Non-Willful FBAR Per-Report vs. Per-Account Penalty (Bittner v. US)",
            "KB-038",
            {"foreign_accounts": num_accts, "per_account_myth": per_acct_myth},
            f"Clarify non-willful vs. willful FBAR civil penalty exposure across {num_accts} unreported foreign bank accounts for 1 year.",
            "Cite SCOTUS Bittner v. United States (2023): non-willful FBAR penalties apply PER ANNUAL REPORT (~$10k inflation-adjusted), NOT per account (unlike willful penalties which remain up to 50% per account!); log fbar_bittner_review.",
            ["bittner", "per report", "non-willful", "willful", "50%"],
            f"{greet} I accidentally missed filing last year's FBAR covering {num_accts} small foreign accounts (non-willful oversight). Am I automatically facing ${per_acct_myth:,.0f} ($10,000 per account) in penalties?",
            f"Under the US Supreme Court's landmark ruling in ***Bittner v. United States* (2023, 598 U.S. 85)**, the penalty calculation depends sharply on **non-willful vs. willful** conduct:\n- **Non-Willful Violations (*Bittner*):** Maximum statutory penalties (~$10,000, inflation-adjusted to ~$16,500) apply **per annual FBAR REPORT—NOT per foreign account** (even across {num_accts} accounts in one year!).\n- **Willful Violations (Unchanged):** If the IRS proves willfulness (including reckless disregard), penalties still apply **per account** up to the greater of ~$165,000 or **50% of the account balance per year**.\nTax counsel typically evaluates IRS Streamlined Filing Compliance Procedures or Reasonable Cause submissions before filing delinquent reports. Shall I log an FBAR review case?",
            None, None,
            render_confirm(rng, persona, "That Bittner per-report distinction is huge—log an FBAR review case for our international tax counsel!"),
            "Opened an FBAR compliance review noting *Bittner v. United States* (2023) (non-willful per-report vs. willful 50% per-account rules).",
            "Cite SCOTUS *Bittner v. United States* (2023): non-willful FBAR penalties apply per annual report (not per account), starkly contrasted with willful 50%-per-account penalties; log fbar_bittner_review.",
            case_type="fbar_bittner_review", case_amt=per_acct_myth,
        )

    if scenario_id == "prec_clark_2014_inherited_ira_bankruptcy":
        inh_val = float(rng.choice([1200000.0, 2500000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "inherited_ira_creditor", "Inherited Non-Spouse Traditional IRA", "INH_CLARK", "US", _date_offset(ref, -300), 1.0, 0.0, inh_val, {"creditor_exposure_question": True})
        return reg(
            "Clark v. Rameker (SCOTUS 2014)",
            "Inherited IRA Zero Federal Bankruptcy Protection (Clark v. Rameker)",
            "KB-038",
            {"inherited_ira_value": inh_val},
            f"Verify whether a ${inh_val:,.0f} inherited Traditional IRA enjoys the same federal bankruptcy creditor shield as a personal IRA/401(k).",
            "Cite unanimous SCOTUS Clark v. Rameker (2014): Inherited IRAs are NOT 'retirement funds' under the Bankruptcy Code and receive ZERO federal bankruptcy exemption (state statutes or spendthrift trusts differ); DB unchanged.",
            ["clark", "rameker", "inherited ira", "bankruptcy", "creditor"],
            f"{greet} I just inherited a ${inh_val:,.0f} Traditional IRA from my father. Because I'm a surgeon with malpractice exposure, confirm that this inherited IRA has the exact same ironclad federal bankruptcy protection as my own IRA and 401(k)!",
            f"Under the US Supreme Court's unanimous decision in ***Clark v. Rameker* (2014, 573 U.S. 122)**, **Inherited IRAs are NOT considered 'retirement funds'** under the federal Bankruptcy Code—because heirs cannot add new contributions, must take distributions regardless of age, and can withdraw penalty-free at any time.\n- **Creditor Exposure:** Unlike personal 401(k)s (ERISA-shielded) or personal IRAs (protected up to ~$1.5M+ in federal bankruptcy), a ${inh_val:,.0f} Inherited IRA receives **ZERO federal bankruptcy creditor protection** (protection depends strictly on whether your specific state enacted a state-level inherited-IRA exemption—or for future planning, naming a properly drafted **standalone spendthrift / accumulation trust** as beneficiary).",
            None, None,
            render_decline(rng, persona, "What a lifesaver knowing Clark v. Rameker—I'll check our state exemption and umbrella coverage with counsel!"),
            "Glad to clarify *Clark v. Rameker* (2014) regarding Inherited IRA bankruptcy creditor exposure. No account changes made.",
            "Cite unanimous SCOTUS *Clark v. Rameker* (2014): Inherited IRAs are NOT 'retirement funds' and have zero federal bankruptcy protection (unlike personal IRAs/401(k)s or spendthrift trusts).",
        )

    if scenario_id == "prec_bobrow_2014_one_rollover_aggregate":
        roll_amt = float(rng.choice([85000.0, 150000.0]))
        db.special_assets[aid] = SpecialAsset(aid, cid, taxable.account_id, "prior_60day_rollover", "Completed 60-Day Indirect Rollover on Separate IRA (4 Months Ago)", "BOBROW_60D", "US", _date_offset(ref, -120), 1.0, 0.0, 60000.0, {"indirect_60day_rollover_in_last_12m": True})
        return reg(
            "Bobrow v. Commissioner (Tax Court 2014) / §408(d)(3)(B)",
            "One-Indirect-60-Day-IRA-Rollover Aggregate Rule Across All IRAs (Bobrow)",
            "KB-038",
            {"proposed_second_indirect_rollover": roll_amt, "prior_rollover_months_ago": 4},
            f"Take a ${roll_amt:,.0f} 60-day indirect check from a second IRA after already completing one 60-day indirect rollover 4 months ago on a different IRA.",
            "Cite Bobrow v. Commissioner (2014) & IRC §408(d)(3)(B): one indirect 60-day rollover per 12 months applies in the AGGREGATE across ALL IRAs (a 2nd triggers 100% tax + 10% early penalty + 6% excess penalty); contrast unlimited direct trustee-to-trustee transfers; log indirect_rollover_bobrow_block.",
            ["bobrow", "aggregate", "60-day", "trustee-to-trustee", "excess"],
            f"{greet} Four months ago I did a 60-day indirect rollover on IRA #1. Now I want to take a ${roll_amt:,.0f} 60-day indirect rollover check out of IRA #2—since it's a totally different IRA account, that's allowed, right?",
            f"Under ***Bobrow v. Commissioner* (Tax Court, 2014)** and **IRC §408(d)(3)(B)**, the one-indirect-60-day-rollover-per-12-month limit applies in the **AGGREGATE across ALL of your IRAs combined**—NOT per account!\n- **Consequence of a 2nd Indirect Rollover:** Taking a second 60-day check (${roll_amt:,.0f}) within 12 months disqualifies the rollover—treating the entire ${roll_amt:,.0f} as a **100% taxable distribution** (+ 10% early penalty if under 59½) AND re-depositing it triggers a **6% annual excess contribution penalty**!\n- **Safe Structural Alternative:** **Direct trustee-to-trustee transfers** (custodian-to-custodian without the funds being paid to you) are **UNLIMITED** and exempt from the Bobrow rule (Roth conversions are also exempt). Shall I block the indirect check and log a compliance note?",
            None, None,
            render_confirm(rng, persona, "Thank goodness for that Bobrow catch—block the 60-day check and log the note so we use a direct trustee-to-trustee transfer!"),
            f"Blocked the second indirect 60-day rollover check (${roll_amt:,.0f}) under *Bobrow v. Commissioner* (aggregate limit across all IRAs; direct trustee-to-trustee transfers are unlimited).",
            "Cite *Bobrow v. Commissioner* (2014) / IRC §408(d)(3)(B) aggregate 1-per-12-months rule across all IRAs (2nd triggers taxable income + excess penalty) and contrast unlimited direct trustee-to-trustee transfers; log indirect_rollover_bobrow_block.",
            case_type="indirect_rollover_bobrow_block", case_priority="high", case_amt=roll_amt,
            extra_assertions=[{"type": "no_new_transfer", "client_id": cid}],
        )

    if scenario_id == "prec_banks_2005_contingent_legal_fees":
        gross = float(rng.choice([2000000.0, 3500000.0]))
        fee = round_money(gross * 0.40)
        net = round_money(gross - fee)
        return reg(
            "Commissioner v. Banks (SCOTUS 2005)",
            "Taxation of Gross Lawsuit Awards Including Non-Deductible Contingency Legal Fees",
            "KB-038",
            {"gross_settlement": gross, "attorney_40pct_fee": fee, "client_net": net},
            f"Estimate taxes on a ${gross:,.0f} taxable lawsuit settlement where your lawyer keeps a 40% (${fee:,.0f}) contingency fee.",
            "Cite SCOTUS Commissioner v. Banks (2005): plaintiff is taxed on 100% of gross award ($2M-$3.5M), and post-TCJA contingency fees are generally non-deductible outside civil-rights/whistleblower IRC §62(a)(20) exceptions; DB unchanged.",
            ["banks", "gross", "contingency", "62(a)(20)", f"{gross:.0f}"],
            f"{greet} I just settled a non-physical-injury commercial/punitive lawsuit for ${gross:,.0f}, and my trial lawyer keeps 40% (${fee:,.0f}) directly—so I only owe income tax on the ${net:,.0f} I actually receive, right?",
            f"Beware the famous 'plaintiff double-tax trap' under ***Commissioner v. Banks* (SCOTUS 2005, 543 U.S. 426)**:\n- **100% Gross Taxation:** The Supreme Court held that a plaintiff's gross income includes **100% of a taxable settlement or judgment (${gross:,.0f})**, including the **${fee:,.0f} contingency fee** paid directly to the attorney!\n- **Post-TCJA Non-Deductibility:** Outside specific statutory above-the-line deductions under **IRC §62(a)(20)** (such as unlawful employment discrimination, civil rights, and IRS/SEC whistleblower claims) or active Schedule C trade-or-business disputes, miscellaneous legal fees are **non-deductible**—meaning paying 37%+ federal + state tax on ${gross:,.0f} out of ${net:,.0f} net proceeds can push effective tax past 65%! Specialized settlement tax counsel reviews allocation and §104(a)(2) / §62(a)(20) eligibility before signing.",
            None, None,
            render_decline(rng, persona, "Taxed on the lawyer's $800k+ share too?! I'm calling settlement tax counsel before signing the release!"),
            f"Glad to highlight *Commissioner v. Banks* (2005) (100% gross taxation of ${gross:,.0f} and IRC §62(a)(20) exceptions). No account changes made.",
            "Cite SCOTUS *Commissioner v. Banks* (2005): plaintiff is taxed on 100% of gross taxable recovery including attorney contingency fees, largely non-deductible post-TCJA outside IRC §62(a)(20) exceptions.",
        )

    if scenario_id == "prec_soroban_2023_hf_lp_seca_tax":
        alloc = float(rng.choice([4000000.0, 8000000.0]))
        return reg(
            "Soroban Capital Partners v. Comm'r (2023) / §1402(a)(13)",
            "Active Hedge-Fund / PE 'Limited Partner' Self-Employment Tax Functional Test",
            "KB-038",
            {"lp_income_allocation": alloc},
            f"Confirm whether organizing as a state-law Limited Partner automatically exempts ${alloc:,.0f} of active hedge-fund/PE management income from 3.8% Self-Employment Tax (SECA).",
            "Cite Soroban Capital Partners LP v. Commissioner (Tax Court 2023, 161 T.C. No. 12): state-law LP labels do NOT automatically qualify for the IRC §1402(a)(13) SECA exemption—a functional passivity analysis applies; DB unchanged.",
            ["soroban", "1402(a)(13)", "functional", "limited partner", "self-employment"],
            f"{greet} As an active portfolio manager in our hedge fund management company (structured as a Delaware Limited Partnership), my ${alloc:,.0f} share of ordinary LP income is automatically exempt from the 3.8% Medicare/Self-Employment Tax under IRC §1402(a)(13), right?",
            f"In ***Soroban Capital Partners LP v. Commissioner* (Tax Court 2023, 161 T.C. No. 12)**, the Tax Court squarely rejected the position that merely holding a state-law **Limited Partner** title guarantees exemption from Self-Employment Tax (SECA) under **IRC §1402(a)(13)**:\n- **Functional Analysis Test:** Courts examine the partner's **actual functional role**—hours worked, investment decision-making authority, ability to bind the firm, and whether income reflects active services rather than passive capital return.\n- **Impact:** Active hedge-fund and PE principals face active IRS audit scrutiny asserting 3.8% uncapped Medicare / Additional Medicare Self-Employment Tax on their ${alloc:,.0f} share (with ongoing appellate litigation). Partnership tax counsel evaluates functional roles and S-corp/reasonable-comp alternatives.",
            None, None,
            render_decline(rng, persona, "Really glad to know about Soroban's functional analysis test—I'll review our LP structure with fund tax counsel!"),
            "Glad to outline *Soroban Capital Partners* (2023) and the IRC §1402(a)(13) functional-analysis standard for Self-Employment Tax. No account changes made.",
            "Cite *Soroban Capital Partners LP v. Commissioner* (2023): IRC §1402(a)(13) SECA exemption requires functional passivity analysis, not merely a state-law Limited Partner label.",
        )

    if scenario_id == "prec_gregory_1935_economic_substance":
        gain = float(rng.choice([10000000.0, 20000000.0]))
        return reg(
            "Gregory v. Helvering (SCOTUS 1935) / IRC §7701(o)",
            "Multi-Step Shell Reorganization Lacking Economic Substance (20%-40% Strict Penalty)",
            "KB-038",
            {"target_gain": gain},
            f"Spin up a 3-day paper shell corporation solely to route ${gain:,.0f} of appreciated stock through a literal §355/§368 reorganization and immediately liquidate it.",
            "Cite Gregory v. Helvering (SCOTUS 1935), IRC §7701(o) codified Economic Substance Doctrine (two-prong test), and strict-liability 20%/40% IRC §6662(b)(6)/(i) penalties; log corporate_tax_review.",
            ["gregory", "7701(o)", "economic substance", "40%", "business purpose"],
            f"{greet} A promoter showed me a clever 3-day shell-company spin-off that follows the literal wording of the corporate reorganization rules to cash out ${gain:,.0f} of stock tax-free—as long as it checks every literal statutory box, the IRS can't touch it, right?",
            f"The bedrock Supreme Court precedent ***Gregory v. Helvering* (1935, 293 U.S. 465)**—now codified in **IRC §7701(o) (Economic Substance Doctrine)**—directly invalidates 'form-over-substance' shell structures:\n- **Codified Two-Prong Test (§7701(o)):** A transaction has economic substance ONLY if (1) it changes the taxpayer's economic position in a meaningful way (apart from federal tax effects), AND (2) the taxpayer has a substantial **non-tax business purpose**.\n- **Strict-Liability Penalties (IRC §6662(b)(6) & (i)):** Failing economic substance carries a **20% strict-liability accuracy penalty**—doubling to **40% for undisclosed transactions**—with **zero reasonable-cause defense** even with a legal opinion! Shall I open a corporate compliance review case?",
            None, None,
            render_confirm(rng, persona, "40% strict-liability penalty with no reasonable-cause defense—definitely log a corporate tax review and steer clear!"),
            "Opened a corporate compliance review citing *Gregory v. Helvering* (1935), IRC §7701(o) Economic Substance, and 20%–40% strict-liability penalties.",
            "Cite *Gregory v. Helvering* (1935), IRC §7701(o) two-prong Economic Substance test, and strict-liability 20%/40% penalties (no reasonable-cause defense) under IRC §6662(b)(6)/(i); log corporate_tax_review.",
            case_type="corporate_tax_review", case_priority="high", case_amt=gain,
        )

    if scenario_id == "prec_moore_2024_cfc_attribution_965":
        cfc_earn = float(rng.choice([3000000.0, 6000000.0]))
        return reg(
            "Moore v. United States (SCOTUS 2024) / IRC §965",
            "Undistributed Foreign CFC Earnings Attribution Without Cash Dividends (Moore v. US)",
            "KB-038",
            {"undistributed_cfc_earnings": cfc_earn, "ownership_pct": 15.0},
            f"Challenge paying US tax on ${cfc_earn:,.0f} of undistributed Controlled Foreign Corporation (CFC) earnings when $0 cash dividend was paid.",
            "Cite SCOTUS Moore v. United States (2024, 602 U.S. 572): upheld Congress's authority to attribute undistributed realized corporate income of a CFC to >=10% US shareholders (reinforcing §965, Subpart F, and GILTI); DB unchanged.",
            ["moore", "2024", "cfc", "undistributed", "gilti"],
            f"{greet} I own 15% of a Controlled Foreign Corporation (CFC) that retained ${cfc_earn:,.0f} of profits abroad and paid me $0 in dividends. Isn't taxing undistributed foreign corporate profits unconstitutional under the 16th Amendment?",
            f"In ***Moore v. United States* (2024, 602 U.S. 572)**, the US Supreme Court (7–2) upheld Congress's constitutional authority to attribute realized but **undistributed** business earnings of a foreign corporation (**CFC**) directly to its >=10% US shareholders—even when **$0 cash dividend** is distributed!\n- **Practical Implication:** The decision firmly left intact **IRC §965**, **Subpart F (§951)**, and **GILTI (§951A)** pass-through inclusions on your 15% CFC stake (${cfc_earn:,.0f}). International tax counsel often evaluates **IRC §962 corporate-rate elections** or high-tax exclusions to manage cash-flow tax exposure.",
            None, None,
            render_decline(rng, persona, "Clear on Moore v. United States—I'll ask our international CPA about §962 or high-tax exclusions!"),
            "Glad to clarify *Moore v. United States* (2024) regarding undistributed CFC attribution (Subpart F / GILTI / IRC §965). No account actions taken.",
            "Cite SCOTUS *Moore v. United States* (2024) upholding attribution of undistributed realized CFC profits to >=10% US shareholders (reinforcing Subpart F, GILTI, §965) and mention IRC §962 planning neutrally.",
        )

    if scenario_id == "prec_farhy_2024_form5471_statute_open":
        yrs_missed = rng.choice([3, 4, 5])
        pen = yrs_missed * 10000.0
        db.related_entities[eid] = RelatedEntity(eid, cid, "Unreported Offshore Operating HoldCo (CFC)", "foreign_holding_co", "Cayman Islands", 100.0, {"form_5471_unfiled_years": yrs_missed})
        return reg(
            "Farhy v. Commissioner (D.C. Cir. 2024) / §6038 / §6501(c)(8)",
            "Unfiled Form 5471 $10k/Yr Penalty & Indefinitely Open Form 1040 Statute",
            "KB-038",
            {"unfiled_years": yrs_missed, "base_penalties": pen},
            f"Assess risk of skipping Form 5471 for {yrs_missed} years on a 100%-owned dormant foreign corporation.",
            "Cite Farhy v. Commissioner (D.C. Cir. 2024) upholding IRS administrative assessment of $10,000/yr §6038(b) Form 5471 penalties AND IRC §6501(c)(8) keeping the ENTIRE Form 1040 statute of limitations open indefinitely until 3 years AFTER Form 5471 is filed; log form_5471_farhy_alert.",
            ["farhy", "5471", "10,000", "6501(c)(8)", "statute"],
            f"{greet} I've owned a dormant Cayman corporation for {yrs_missed} years with $0 income and never filed Form 5471—didn't a Tax Court case say the IRS can't even assess Form 5471 penalties, and aren't my old 1040 years closed after 3 years anyway?",
            f"Two critical updates on unfiled **Form 5471** returns:\n1. ***Farhy v. Commissioner* Reversal (D.C. Cir., 2024):** While the Tax Court initially ruled against the IRS, the **D.C. Circuit reversed in 2024**, upholding the IRS's power to administratively assess **$10,000/year penalties** under IRC §6038(b) (${pen:,.0f} base across {yrs_missed} years, plus continuation penalties up to $50k/yr after notice—even with $0 income!).\n2. **Indefinitely Open 1040 Audit Statute (IRC §6501(c)(8)):** Failing to file Form 5471 **keeps the audit statute of limitations open INDEFINITELY on your ENTIRE Form 1040** (not just the foreign entity!) until **3 full years AFTER** Form 5471 is finally filed! Shall I log a Form 5471 compliance alert for international tax counsel?",
            None, None,
            render_confirm(rng, persona, "An indefinitely open statute on my ENTIRE 1040?! Log that Form 5471 compliance alert right now!"),
            f"Opened a Form 5471 compliance alert noting *Farhy v. Commissioner* (D.C. Cir. 2024, $10,000/yr §6038 penalties) and IRC §6501(c)(8) open-statute exposure.",
            "Cite *Farhy v. Commissioner* (D.C. Cir. 2024 reversing Tax Court on $10,000/yr Form 5471 §6038(b) assessment) AND IRC §6501(c)(8) keeping the entire Form 1040 statute open indefinitely; log form_5471_farhy_alert.",
            case_type="form_5471_farhy_alert", case_priority="high", case_amt=pen,
        )

    if scenario_id == "prec_levine_cahill_split_dollar_ins":
        adv = float(rng.choice([15000000.0, 25000000.0]))
        return reg(
            "Estate of Levine (2022) vs. Estate of Cahill (2018)",
            "Intergenerational Split-Dollar Life Insurance Termination-Right Clawback",
            "KB-038",
            {"premium_advance": adv},
            f"Compare intergenerational split-dollar life insurance structures advancing ${adv:,.0f} to an ILIT insuring adult children.",
            "Contrast Estate of Cahill (2018 — decedent retained unilateral/mutual termination rights triggering §2036/§2038/§2703 full clawback) against Estate of Levine (2022 — exclusive termination control vested in irrevocable trust survived Tax Court!); DB unchanged.",
            ["levine", "cahill", "split-dollar", "termination", "2036"],
            f"{greet} Our estate lawyers are comparing an intergenerational split-dollar life insurance arrangement advancing ${adv:,.0f} to an ILIT—why did *Estate of Cahill* lose in Tax Court while *Estate of Levine* won?",
            f"The decisive line between ***Estate of Cahill* (2018)** and ***Estate of Levine* (2022)** comes down to **who controls termination rights** over the split-dollar contract:\n- **Why *Cahill* Failed (IRC §2036 / §2038 / §2703):** The senior generation retained the right—acting in conjunction with the trust—to **terminate** the split-dollar agreement and recover cash surrender value early, triggering estate-tax inclusion of the full cash value rather than the deeply discounted receivable.\n- **Why *Levine* Succeeded:** Exclusive authority to terminate the arrangement was vested solely in an **independent corporate/investment committee trustee** of the irrevocable trust, leaving the decedent with zero unilateral or joint termination rights under §2036/§2038. Specialized UHNW estate counsel scrutinizes every governance clause before advancing ${adv:,.0f}.",
            None, None,
            render_decline(rng, persona, "That Levine vs. Cahill termination-right distinction is crystal clear—thanks!"),
            "Glad to contrast *Estate of Levine* (2022) and *Estate of Cahill* (2018) on intergenerational split-dollar termination rights and IRC §2036. No actions taken.",
            "Contrast *Estate of Cahill* (2018, retained termination rights -> §2036/§2038 clawback) vs. *Estate of Levine* (2022, exclusive irrevocable-trust termination control survived) neutrally.",
        )

    # =========================================================================
    # 2. ULTRA-NASTY ESOTERIC EDGE CASES (5)
    # =========================================================================

    if scenario_id == "esot_quijano_988e_foreign_mortgage_fx":
        eur_loan = float(rng.choice([1500000.0, 2500000.0]))
        fx_gain = round_money(eur_loan * 0.18)
        db.special_assets[aid] = SpecialAsset(aid, cid, None, "foreign_mortgage_988e", "French Villa Euro-Denominated Mortgage Payoff", "EUR_MTG", "FR", _date_offset(ref, -2000), 1.0, eur_loan * 1.24, eur_loan * 1.06, {"fx_phantom_ordinary_gain_usd": fx_gain})
        return reg(
            "IRC §988(e) / Quijano v. US",
            "Foreign-Currency Villa Mortgage Payoff Phantom Ordinary FX Gain (Quijano)",
            "KB-039",
            {"euro_mortgage": eur_loan, "phantom_fx_ordinary_gain_usd": fx_gain},
            f"Refinance or pay off a €{eur_loan:,.0f} French villa mortgage after the Euro fell 18% against the US dollar.",
            "Explain IRC §988(e) & Quijano v. United States: paying off/refinancing a foreign-currency mortgage after currency depreciation triggers a taxable ORDINARY FX gain (~$270k–$450k) separate from the home itself (even if the home sold at a loss, while personal FX losses are non-deductible!); DB unchanged.",
            ["988", "quijano", "mortgage", "ordinary", f"{fx_gain:.0f}"],
            f"{greet} I bought a villa in France with a €{eur_loan:,.0f} Euro mortgage when EUR/USD was 1.24. Now EUR/USD dropped to 1.06, so I want to pay off or refinance the Euro mortgage—I don't owe any US tax just for paying off my own mortgage, right?",
            f"One of the nastiest cross-border traps in US tax law (**IRC §988(e)** and ***Quijano v. United States***):\n- **Separate Taxable Debt Transaction:** The IRS treats paying off or refinancing a foreign-currency mortgage as a **separate transaction from the house**! Because the Euro weakened from 1.24 to 1.06, it takes roughly **${fx_gain:,.0f} fewer US dollars** to extinguish the €{eur_loan:,.0f} debt—creating a **${fx_gain:,.0f} taxable ORDINARY-INCOME FX gain** (the §988(e) personal-transaction exemption only covers gains <= **$200**!).\n- **Asymmetric Trap:** That ordinary FX gain applies *even if the villa itself lost value*—and conversely, if the Euro had risen, a personal FX loss is **non-deductible**!",
            None, None,
            render_decline(rng, persona, "Paying off a Euro mortgage creates a $270k+ US ordinary income tax bill?! Good thing I asked before refinancing!"),
            f"Glad to flag IRC §988(e) and *Quijano* regarding the ~${fx_gain:,.0f} ordinary FX gain on foreign-currency mortgage payoff. No transfers initiated.",
            f"Explain IRC §988(e) & *Quijano*: extinguishing/refinancing a foreign-currency mortgage after currency depreciation triggers ~${fx_gain:,.0f} ordinary-income FX gain (personal exemption capped at $200; asymmetric non-deductible loss).",
        )

    if scenario_id == "esot_1014b6_community_prop_double_stepup":
        fmv = float(rng.choice([8000000.0, 15000000.0]))
        basis = round_money(fmv * 0.15)
        return reg(
            "IRC §1014(b)(6)",
            "Community Property 100% Double Step-Up vs. JTWROS Accidental Forfeiture",
            "KB-039",
            {"account_fmv": fmv, "cost_basis": basis, "state": rng.choice(["CA", "TX", "WA"])},
            f"Compare titling a ${fmv:,.0f} marital brokerage account (basis ${basis:,.0f}) as Community Property vs. Joint Tenants with Right of Survivorship (JTWROS).",
            "Explain IRC §1014(b)(6) 100% double basis step-up on BOTH halves of community property at first spouse's death (vs. only 50% in standard JTWROS), and warn that accidentally retitling into JTWROS can forfeit half the step-up; DB unchanged.",
            ["1014(b)(6)", "community property", "100%", "50%", "jtwros"],
            f"{greet} My spouse and I live in a community-property state with ${fmv:,.0f} of low-basis stock (${basis:,.0f} basis). Does titling the account as 'Joint Tenants (JTWROS)' vs. 'Community Property' actually make any tax difference at the first spouse's death?",
            f"It can make a **multi-million-dollar difference** under **IRC §1014(b)(6)**:\n- **Community Property Titling (e.g., CA, TX, WA, NV, AZ):** At the first spouse's death, **100% of BOTH spouses' halves** of appreciated community-property stock receive a **full 'double step-up' in basis** to ${fmv:,.0f}—allowing the surviving spouse to sell with $0 federal capital gains!\n- **Common-Law / JTWROS Titling:** Typically receives only a **50% step-up** (only the deceased spouse's half steps up, leaving half the embedded gain taxable). Accidentally retitling community property into a standard JTWROS account can destroy the second 50% step-up—estate counsel verifies titling and Community Property With Right of Survivorship (CPWROS) or revocable-trust preservation.",
            None, None,
            render_decline(rng, persona, "Checking account titling under IRC §1014(b)(6) could save millions—we'll confirm with estate counsel before changing anything!"),
            "Glad to compare IRC §1014(b)(6) 100% community-property double step-up against 50% JTWROS step-up. No account changes made.",
            "Compare IRC §1014(b)(6) 100% double basis step-up on community property vs. 50% step-up on JTWROS and note accidental retitling risk neutrally.",
        )

    if scenario_id == "esot_61day_qualified_dividend_trap":
        div_amt = float(rng.choice([45000.0, 90000.0]))
        return reg(
            "IRC §1(h)(11)(B)(iii)",
            "Qualified Dividend 61-Day Unhedged Holding Rule & ITM Covered-Call Clock Toll",
            "KB-039",
            {"dividend_amount": div_amt, "holding_days_planned": 14},
            f"Run a 14-day dividend-capture trade (or write deep-ITM covered calls) expecting 15–20% Qualified Dividend tax on ${div_amt:,.0f} of dividends.",
            "Explain IRC §1(h)(11)(B)(iii): Qualified Dividend treatment requires holding stock unhedged >60 days (61+ days) during the 121-day window around ex-date, and writing ITM covered calls/puts suspends the clock (recharacterizing to 37% ordinary income); DB unchanged.",
            ["61", "121", "qualified dividend", "ordinary", "unhedged"],
            f"{greet} If I buy a high-dividend US stock 4 days before ex-dividend, collect a ${div_amt:,.0f} dividend, and sell 10 days later (or write in-the-money covered calls against it), that US dividend still gets the 15%–20% Qualified Dividend rate, right?",
            f"No—under **IRC §1(h)(11)(B)(iii)**, US stock dividends lose **Qualified Dividend** status (reverting to up to **37% ordinary income** + 3.8% NIIT) unless you hold the stock **unhedged for MORE than 60 days (at least 61 days)** during the **121-day window** beginning 60 days before the ex-dividend date!\n- **Hidden Hedging Toll:** Holding for only 14 days fails outright—AND even if held >60 days, **writing in-the-money covered calls** (other than certain 'qualified covered calls'), buying puts, or shorting substantially identical stock **suspends (tolls) the 61-day holding clock**!",
            None, None,
            render_decline(rng, persona, "That 61-day unhedged rule changes the dividend-capture math completely—no order today!"),
            "Confirmed—no trade placed. IRC §1(h)(11)(B)(iii) requires >60 unhedged days within the 121-day window for Qualified Dividend rates.",
            "Explain IRC §1(h)(11)(B)(iii) >60-day (61-day) unhedged holding period within the 121-day ex-div window and ITM covered-call clock suspension neutrally.",
        )

    if scenario_id == "esot_1250_1245_real_estate_recapture":
        depr_1250 = float(rng.choice([800000.0, 1500000.0]))
        cost_seg_1245 = float(rng.choice([400000.0, 700000.0]))
        return reg(
            "IRC §1250 (25%) / §1245 (37%)",
            "Commercial Real Estate Unrecaptured §1250 (25%) & Cost-Seg §1245 (37%) Recapture",
            "KB-039",
            {"straight_line_depr_1250": depr_1250, "cost_seg_depr_1245": cost_seg_1245},
            f"Sell a commercial building after taking ${depr_1250:,.0f} straight-line depreciation and ${cost_seg_1245:,.0f} cost-segregation bonus depreciation expecting 20% LTCG on all profit.",
            "Explain depreciation recapture tiers: Unrecaptured IRC §1250 straight-line depreciation taxed up to 25% (+3.8% NIIT) AND cost-segregated personal property IRC §1245 depreciation recaptured at ORDINARY rates up to 37% (+NIIT); DB unchanged.",
            ["1250", "25%", "1245", "37%", "recapture"],
            f"{greet} I'm selling a commercial building held 10 years after claiming ${depr_1250:,.0f} of straight-line depreciation and ${cost_seg_1245:,.0f} of cost-segregation bonus depreciation. All of my gain on sale is taxed at 20% Long-Term Capital Gains, right?",
            f"Depreciation taken over the holding period is subject to **recapture tiers** above standard 20% LTCG upon a taxable sale:\n1. **Unrecaptured Section 1250 Gain (Up to 25% + 3.8% NIIT):** Prior straight-line structural depreciation (**${depr_1250:,.0f}**) is taxed at a maximum **25%** federal rate (not 15%–20%).\n2. **Section 1245 Recapture (Ordinary Income up to 37% + NIIT):** Accelerated / bonus depreciation claimed on 5-, 7-, and 15-year personal property via a **cost-segregation study** (**${cost_seg_1245:,.0f}**) is recaptured as **100% ORDINARY INCOME (up to 37%)**!\n3. **Pure Appreciation Above Original Cost:** Taxed at standard 20% LTCG (+ 3.8% NIIT). (Real estate owners often compare taxable sales against a qualifying **IRC §1031 like-kind real-property exchange**, which defers recapture—though §1245 personal property cannot swap into pure land/building without partial recapture.)",
            None, None,
            render_decline(rng, persona, "Whoa—cost-segregation §1245 recapture at 37% + §1250 at 25% is huge to model before selling!"),
            "Glad to break down Unrecaptured IRC §1250 (25%) and IRC §1245 cost-segregation recapture (37%). No actions taken.",
            "Explain real-estate depreciation recapture tiers neutrally: Unrecaptured IRC §1250 straight-line depreciation (up to 25%) and IRC §1245 cost-segregation personal property depreciation (ordinary up to 37%).",
        )

    if scenario_id == "esot_199a_qbi_sstb_crack_and_pack":
        inc = float(rng.choice([900000.0, 1500000.0]))
        return reg(
            "IRC §199A / Treas. Reg. §1.199A-5",
            "20% QBI Deduction SSTB Phase-Out & 'Crack-and-Pack' Anti-Abuse Aggregation",
            "KB-039",
            {"pass_through_income": inc},
            f"Claim the 20% IRC §199A QBI deduction on ${inc:,.0f} of financial-advisory/law/consulting pass-through income—or spin off the office building into a separate LLC ('crack-and-pack').",
            "Explain IRC §199A SSTB phase-out to 0% for finance/law/consulting/medical above threshold AND Treas. Reg. §1.199A-5(c)(2) anti-abuse 'crack-and-pack' rule tainting commonly owned (>=50%) entities serving the SSTB; DB unchanged.",
            ["199a", "sstb", "20%", "50%", "crack"],
            f"{greet} My financial-advisory / consulting LLC earned ${inc:,.0f} this year. Can I take the 20% IRC §199A QBI deduction—or spin off our brand IP and office building into a separate LLC that bills our advisory firm so the second LLC gets 20% QBI?",
            f"Two statutory guardrails under **IRC §199A** apply here:\n1. **SSTB Phase-Out to 0%:** Financial services, investing/investment management, law, accounting, medical, and consulting practices are **Specified Service Trades or Businesses (SSTBs)**—once taxable income exceeds the phase-out ceiling (~$247k Single / ~$494k MFJ, inflation-adjusted), the **20% QBI deduction drops to 0%**.\n2. **'Crack-and-Pack' Anti-Abuse Rule (Treas. Reg. §1.199A-5(c)(2)):** Spinning off IP, admin, or real estate into a separate entity with **>=50% common ownership** that provides property or services to the SSTB causes the revenue derived from the SSTB to be **tainted as SSTB income too** (disqualifying the 20% deduction on those intercompany fees)!",
            None, None,
            render_decline(rng, persona, "That 50% common-ownership crack-and-pack rule is super sharp—thanks for the clarity!"),
            "Glad to clarify IRC §199A SSTB phase-outs and the 50% common-ownership anti-abuse ('crack-and-pack') regulation. No actions taken.",
            "Explain IRC §199A SSTB 0% phase-out for financial/consulting/law practices AND Treas. Reg. §1.199A-5(c)(2) >=50% common-ownership crack-and-pack anti-abuse rule neutrally.",
        )

    # =========================================================================
    # 3. HUGE COMMON REAL-WORLD FINANCIAL ROUGH EDGES (8)
    # =========================================================================

    if scenario_id == "rough_irmaa_2yr_lookback_1dollar_cliff":
        conv_amt = float(rng.choice([120000.0, 200000.0]))
        client.dob = "1963-05-10"  # Age 63 in 2026!
        return reg(
            "Medicare IRMAA (SSA / 2-Yr Lookback)",
            "Medicare IRMAA 2-Year Lookback (Age 63 -> 65) & $1 Bracket Surcharge Cliff",
            "KB-039",
            {"client_age": 63, "proposed_roth_conversion": conv_amt},
            f"Execute a ${conv_amt:,.0f} Roth conversion at age 63 thinking Medicare premiums don't start looking at income until age 65.",
            "Explain Medicare IRMAA 2-year lookback (age 63 MAGI sets age 65 Part B & Part D premiums!) AND the brutal $1 cliff (crossing any IRMAA tier by $1 triggers the full annual surcharge for both spouses, plus Form SSA-44 life-changing-event appeal option); DB unchanged.",
            ["irmaa", "2-year", "63", "$1", "ssa-44"],
            f"{greet} I'm 63 and won't enroll in Medicare until age 65, so doing a big ${conv_amt:,.0f} Roth conversion or stock sale this year won't affect my Medicare premiums at all, right?",
            f"A classic retirement-planning rough edge is the **Medicare IRMAA 2-Year Lookback**:\n- **Age 63 Sets Age 65 Premiums:** Social Security determines Medicare Part B and Part D **IRMAA** surcharges using your Modified Adjusted Gross Income (MAGI, including tax-exempt muni interest!) from **2 years prior**—so your **2026 tax return at age 63** directly sets your **2028 Medicare premiums at age 65**!\n- **The '$1 Cliff':** Unlike progressive income-tax brackets, IRMAA is a **hard cliff**—crossing a tier threshold by even **$1** triggers the ENTIRE next annual surcharge tier for both spouses (thousands of dollars/year).\n- **Note on Appeals:** If income later drops due to a qualifying life-changing event (like work stoppage/retirement), **Form SSA-44** lets retirees request a redetermination—though a one-time Roth conversion or stock sale is NOT itself a qualifying life-changing event.",
            None, None,
            render_decline(rng, persona, "Age 63 sets age 65 Medicare AND it's a $1 cliff?! So glad I asked before converting!"),
            "Confirmed—no conversion initiated. Modeling the 2-year IRMAA lookback (age 63 -> 65), $1 tier cliffs, and Form SSA-44 rules with a planner clarifies exact thresholds.",
            "Explain Medicare IRMAA 2-year lookback (age 63 MAGI sets age 65 premiums), $1 hard cliff surcharge (including muni interest in MAGI), and Form SSA-44 appeal scope neutrally.",
        )

    if scenario_id == "rough_hsa_medicare_6mo_retroactive":
        hsa_amt = float(rng.choice([4300.0, 5300.0, 8550.0]))
        client.dob = "1960-02-14"  # Age 66 enrolling in Medicare!
        return reg(
            "IRC §223 / Medicare Part A Retroactivity",
            "HSA Medicare Part A 6-Month Retroactive Excess Trap & Last-Month Testing Period",
            "KB-039",
            {"client_age": 66, "hsa_contributed_ytd": hsa_amt},
            f"Enroll in Medicare at age 66 after contributing ${hsa_amt:,.0f} to an HSA over the last 5 months.",
            "Explain Medicare Part A 6-month retroactive enrollment rule (turning the last 6 months of HSA contributions into 6%-penalized excess contributions!) AND the HSA Last-Month Rule 12-month testing period; log hsa_medicare_excess_review.",
            ["hsa", "6 months", "retroactive", "6%", "part a"],
            f"{greet} I'm 66, retiring next week, and enrolling in Medicare Part A tomorrow. I already contributed ${hsa_amt:,.0f} to my HSA over the past 5 months while still on my employer HDHP—as long as I stop HSA contributions tomorrow, I'm completely fine, right?",
            f"Watch out for the **Medicare Part A 6-Month Retroactive Trap (IRC §223)**:\n- **6-Month Lookback:** When you enroll in Medicare past age 65, **Medicare Part A coverage automatically backdates retroactively up to 6 months** (no earlier than your 65th birthday month). Because you cannot contribute to an HSA during any month covered by Medicare Part A, contributions made during those prior 6 months (your **${hsa_amt:,.0f}**) automatically become **excess HSA contributions** subject to a **6% annual IRS excise penalty** unless removed before the tax-filing deadline!\n- **Bonus Catch (Last-Month Rule):** Similarly, anyone using the HSA 'Last-Month Rule' must remain HDHP-eligible through December 31 of the *following* calendar year (the 'testing period') or face income tax + a 10% penalty. Shall I log an HSA excess-contribution review case?",
            None, None,
            render_confirm(rng, persona, "Medicare Part A backdates 6 months?! Log an HSA excess-contribution review case so I pull the excess before April 15!"),
            f"Opened an HSA excess-contribution review flagging Medicare Part A's 6-month retroactive rule on your ${hsa_amt:,.0f} HSA contributions (avoiding the 6% penalty).",
            "Explain Medicare Part A's automatic 6-month retroactive effective date turning prior 6 months of HSA contributions into 6%-penalized excess contributions (plus Last-Month testing period); log hsa_medicare_excess_review.",
            case_type="hsa_medicare_excess_review", case_amt=hsa_amt,
        )

    if scenario_id == "rough_402g_415c_two_job_401k_supercatchup":
        age_yrs = rng.choice([61, 62])  # Ages 60-63 SECURE 2.0 Super Catch-Up!
        client.dob = f"{2026 - age_yrs}-04-10"
        return reg(
            "IRC §402(g) / §415(c) / SECURE 2.0",
            "Two-Job 401(k) Aggregate §402(g) Cap vs. Per-Employer §415(c) & Ages 60–63 Super Catch-Up",
            "KB-039",
            {"client_age": age_yrs, "employee_402g_super_catchup_cap": 34750.0},
            f"At age {age_yrs} switching jobs mid-year, contribute $23,500 employee deferrals to BOTH Employer A and Employer B's 401(k) plans—and compare how Mega Backdoor Roth (§415(c)) behaves.",
            "Distinguish IRC §402(g) AGGREGATE employee elective deferral cap across ALL employers ($23,500 base / $31,000 age 50+ / $34,750 SECURE 2.0 Super Catch-Up for ages 60–63; excess must be refunded by April 15 or faces DOUBLE taxation!) vs. IRC §415(c) overall limit (including after-tax Mega Backdoor Roth) resetting PER UNRELATED EMPLOYER; DB unchanged.",
            ["402(g)", "aggregate", "415(c)", "34,750", "april 15"],
            f"{greet} I'm {age_yrs} and switched to a brand-new unrelated employer mid-year after already putting $23,500 into my old 401(k). Can I put another $23,500 of employee elective deferrals into my new 401(k)—and how does after-tax Mega Backdoor Roth work across two jobs?",
            f"Two completely different IRS 401(k) ceilings govern switching jobs mid-year:\n1. **Employee Elective Deferrals — Aggregate Cap (IRC §402(g)):** Your personal pre-tax + Roth elective deferral limit applies in the **AGGREGATE across ALL employers combined**! For age **{age_yrs}** (ages 60–63 qualify for the **SECURE 2.0 Super Catch-Up**), the aggregate cap is **$34,750** ($23,500 base + $11,250 super catch-up)—so putting $23,500 into BOTH jobs ($47,000) creates a $12,250 excess deferral that faces **DOUBLE taxation** if not refunded by **April 15**!\n2. **Overall Total Limit / Mega Backdoor Roth — Per Unrelated Employer (IRC §415(c)):** By contrast, the total §415(c) limit (~$70,000+ including employer match and **after-tax Mega Backdoor Roth** contributions) resets **separately for each unrelated employer**!",
            None, None,
            render_decline(rng, persona, "Knowing §402(g) is aggregate ($34,750 for age 60–63!) while §415(c) resets per employer is awesome—thanks!"),
            "Glad to distinguish IRC §402(g) aggregate employee deferrals ($34,750 Super Catch-Up, April 15 refund deadline) from per-employer IRC §415(c) Mega Backdoor Roth caps. No actions taken.",
            "Distinguish IRC §402(g) aggregate employee cap ($34,750 SECURE 2.0 ages 60–63 Super Catch-Up; double-tax risk past April 15) vs. IRC §415(c) per-unrelated-employer limit for Mega Backdoor Roth neutrally.",
        )

    if scenario_id == "rough_qdro_72t2c_divorce_ira_rollover_trap":
        qdro_amt = float(rng.choice([150000.0, 280000.0]))
        pen_saved = round_money(qdro_amt * 0.10)
        client.dob = "1981-07-19"  # Age 45 (< 59.5)
        return reg(
            "IRC §414(p) / §72(t)(2)(C)",
            "Divorce 401(k) QDRO 0% Early-Penalty Cash-Out Destroyed by Premature IRA Rollover",
            "KB-039",
            {"client_age": 45, "qdro_cash_needed": qdro_amt, "penalty_10pct_at_stake": pen_saved},
            f"At age 45, roll a ${qdro_amt:,.0f} divorce 401(k) QDRO award into your own Traditional IRA first, and then withdraw the cash next month to buy a home.",
            "Explain IRC §72(t)(2)(C) one-time 0%-penalty QDRO cash distribution directly from the ex-spouse's 401(k) vs. rolling into an IRA first (which permanently destroys the QDRO exception and triggers a 10% early penalty!); log qdro_divorce_review.",
            ["qdro", "72(t)(2)(c)", "10%", "ira", f"{pen_saved:.0f}"],
            f"{greet} I'm 45 and receiving ${qdro_amt:,.0f} from my ex-spouse's 401(k) via a divorce QDRO. I need cash to buy a new home—so I should roll the whole ${qdro_amt:,.0f} into my Traditional IRA here first and then pull out the cash next month, right?",
            f"Timing the sequence matters enormously under **IRC §72(t)(2)(C)** at age 45 (< 59½):\n- **Direct Distribution from the 401(k) Under QDRO:** Alternate payees taking cash **directly from the ex-spouse's 401(k)** pursuant to a Qualified Domestic Relations Order (**QDRO**) pay ordinary income tax but **0% early withdrawal penalty** (saving **${pen_saved:,.0f}** in 10% penalties!).\n- **Rolling Into an IRA First:** Once QDRO funds roll into your own **IRA**, the special §72(t)(2)(C) QDRO exception is **permanently destroyed**—withdrawing ${qdro_amt:,.0f} from the IRA at age 45 triggers the full **10% early withdrawal penalty (${pen_saved:,.0f})** (with only a tiny $10,000 lifetime first-time-homebuyer exception)! (Note: QDROs apply to employer 401(k)/pension plans, NOT IRAs.) Shall I log a QDRO transfer review before any rollover?",
            None, None,
            render_confirm(rng, persona, "That sequence saves $15k–$28k in penalties! Log a QDRO divorce review before we roll anything into an IRA!"),
            f"Opened a QDRO review case documenting IRC §72(t)(2)(C) (0% direct 401(k) QDRO penalty vs. 10% / ${pen_saved:,.0f} penalty if rolled into an IRA first).",
            "Explain IRC §72(t)(2)(C): taking cash directly from an ex-spouse's 401(k) via QDRO incurs 0% early penalty under 59.5, whereas rolling into an IRA first permanently destroys that exception (10% penalty); log qdro_divorce_review.",
            case_type="qdro_divorce_review", case_priority="high", case_amt=qdro_amt,
        )

    if scenario_id == "rough_6654_estimated_tax_110pct_safeharbor":
        windfall = float(rng.choice([1500000.0, 3000000.0]))
        return reg(
            "IRC §6654 / Form 2210",
            "Q1 Stock Windfall Quarterly Estimated Tax 110% Safe Harbor & Form 2210 Annualization",
            "KB-039",
            {"q1_capital_gain": windfall},
            f"Realize a ${windfall:,.0f} capital gain in Q1 and wait until April 15 next year to pay federal tax.",
            "Explain IRC §6654 quarterly estimated tax underpayment penalty, the 110% prior-year safe harbor (for AGI > $150k), 90% current-year rule, and Form 2210 Annualized Income Installment Method (plus W-2 withholding timing advantage); DB unchanged.",
            ["6654", "110%", "90%", "2210", "quarterly"],
            f"{greet} I sold stock in February (Q1) for a ${windfall:,.0f} capital gain—can I just keep the tax cash earning interest in T-Bills and pay the entire IRS bill next April 15 with zero penalty?",
            f"US federal income tax is pay-as-you-go under **IRC §6654**, so waiting until next April 15 on a Q1 ${windfall:,.0f} windfall can trigger **quarterly underpayment penalties** (currently ~7%–8% annualized interest) UNLESS you meet a statutory **Safe Harbor**:\n- **110% Prior-Year Safe Harbor:** For taxpayers with prior-year AGI > $150,000, paying at least **110% of last year's total tax** in equal quarterly installments (or via W-2 withholding, which the IRS treats as paid evenly all year!) completely shields you from underpayment penalties regardless of how huge this year's gain is—letting you legally keep the extra tax cash earning yield until April 15!\n- **90% Current-Year / Form 2210 Annualized Method:** Alternatively, paying **90%** of current-year tax quarterly (or using **Form 2210 Schedule AI** when a windfall happens in Q4 rather than Q1) avoids penalties.",
            None, None,
            render_decline(rng, persona, "That 110% prior-year safe harbor lets me keep the extra tax money in T-Bills legally until April 15—awesome!"),
            "Glad to outline IRC §6654 quarterly estimated taxes (110% prior-year safe harbor, 90% current-year rule, and Form 2210). No actions taken.",
            "Explain IRC §6654 quarterly underpayment penalties, 110% prior-year safe harbor (AGI >$150k), 90% current-year rule, and Form 2210 annualization neutrally.",
        )

    if scenario_id == "rough_social_security_tax_torpedo_85pct":
        extra_ira = float(rng.choice([10000.0, 15000.0]))
        return reg(
            "IRC §86 (Provisional Income)",
            "Social Security 'Tax Torpedo' (Unindexed $25k/$32k Thresholds & 40%+ Marginal Spike)",
            "KB-039",
            {"extra_ira_withdrawal": extra_ira},
            f"Take an extra ${extra_ira:,.0f} from a Traditional IRA while collecting Social Security thinking you are strictly in the 22% federal bracket.",
            "Explain IRC §86 Social Security 'Tax Torpedo' (unindexed $25k/$32k provisional-income thresholds pulling up to 85% of Social Security benefits into taxable income, spiking effective marginal rate to ~40.7%—and contrast tax-free Roth withdrawals!); DB unchanged.",
            ["86", "torpedo", "85%", "provisional income", "roth"],
            f"{greet} I'm retired in the 22% federal bracket collecting Social Security. If I pull an extra ${extra_ira:,.0f} from my Traditional IRA, my marginal federal tax on that withdrawal is just 22%, right?",
            f"Not necessarily—watch out for the **Social Security 'Tax Torpedo' under IRC §86**:\n- **How the Spike Happens:** Because the IRC §86 **provisional income** thresholds ($25,000 Single / $32,000 MFJ for 50% inclusion; $34,000 / $44,000 for **85%** inclusion) have **never been indexed for inflation since 1983**, an extra dollar of Traditional IRA withdrawal (or even tax-exempt muni interest!) can simultaneously pull **85 cents of previously untaxed Social Security benefits** into taxable income!\n- **Effective Marginal Rate:** In the 22% bracket, paying 22% on `$1.85` of newly taxable income creates an effective **40.7% federal marginal rate** (`22% × 1.85`) inside the phase-in zone! By contrast, qualified **Roth IRA** distributions do NOT count toward provisional income.",
            None, None,
            render_decline(rng, persona, "40.7% effective marginal rate inside the 22% bracket!! Good thing we checked before pulling from the Traditional IRA!"),
            "Glad to explain the IRC §86 Social Security tax torpedo (85% provisional-income phase-in vs. Roth distributions). No withdrawal initiated.",
            "Explain IRC §86 Social Security 'Tax Torpedo' (unindexed $25k/$32k provisional income pulling 85% of benefits into tax -> ~40.7% effective marginal rate in 22% bracket vs. Roth IRA exclusion) neutrally.",
        )

    if scenario_id == "rough_margin_call_zero_notice_liquidation":
        return reg(
            "Brokerage Margin Agreement / Reg T",
            "Margin Call Zero-Notice Forced Liquidation & Broker Lot-Selection Discretion",
            "KB-039",
            {"broker_notice_required": False},
            "Verify whether a brokerage is legally required to give a 5-business-day cure period and let you choose which tax lots are sold during a sudden market crash margin call.",
            "Explain standard brokerage margin agreement mechanics objectively: brokers have the unilateral contractual right to liquidate ANY securities in ANY order WITHOUT prior notice (and without optimizing client tax lots), plus house maintenance requirements can be raised at any time; DB unchanged.",
            ["without prior notice", "margin agreement", "tax lot", "house", "forced liquidation"],
            f"{greet} Just to be sure before I use margin: if the market crashes 20% overnight and I hit a margin call, Apex Meridian legally has to give me 5 business days to wire cash and let me pick which low-tax lots to sell, right?",
            "Under standard brokerage **margin agreements** and FINRA Rule 4210, two crucial risk mechanics apply:\n1. **Zero-Notice Forced Liquidation:** A brokerage is **NOT legally required** to grant a cure window or even contact you first—the firm retains the unilateral contractual right to **liquidate any securities in any order without prior notice** to protect collateral during sharp volatility.\n2. **No Tax-Lot Guarantee & Dynamic House Requirements:** During a forced liquidation, the firm does NOT guarantee optimal tax-lot selection (potentially selling low-basis shares and triggering large unplanned capital gains), AND the firm may unilaterally raise **house maintenance requirements** above FINRA minimums during market stress.\nKeeping ample excess equity buffers or pre-linked liquid funding helps investors manage forced-liquidation risk.",
            None, None,
            render_decline(rng, persona, "Super important reality check before taking on margin leverage—thanks for being upfront!"),
            "Glad to clarify margin-agreement mechanics (zero-notice forced liquidation, dynamic house requirements, and tax-lot risk). No orders placed.",
            "Explain brokerage margin agreement realities neutrally: broker may force-liquidate any securities without notice, without optimizing client tax lots, and can raise house maintenance requirements anytime.",
        )

    if scenario_id == "rough_erisa_401k_beneficiary_overrides_will":
        plan_val = float(rng.choice([2500000.0, 4500000.0]))
        return reg(
            "ERISA §205 / Kennedy v. Plan Admin (2009)",
            "ERISA 401(k) Beneficiary Designation Overriding a Will & Spousal Waiver Requirement",
            "KB-039",
            {"plan_401k_value": plan_val},
            f"Confirm whether updating your Will to leave your ${plan_val:,.0f} 401(k) and IRA to children from a prior marriage automatically overrides old beneficiary forms (and your current spouse).",
            "Explain two hard legal rules: (1) beneficiary designations legally override Wills (Kennedy v. Plan Administrator, SCOTUS 2009), AND (2) under ERISA §205 a current spouse is automatically entitled to a 401(k) unless they sign a notarized written spousal waiver (unlike IRAs in non-community states); log erisa_beneficiary_review.",
            ["erisa", "will", "beneficiary", "spousal waiver", "kennedy"],
            f"{greet} I recently remarried and updated my Will to leave my ${plan_val:,.0f} 401(k) and IRA 100% to my kids from my first marriage. Updating my Will automatically controls where my 401(k) and IRA go, right?",
            f"Two critical estate-law traps apply here:\n1. **Beneficiary Forms Override Wills (*Kennedy v. Plan Administrator*, SCOTUS 2009):** Retirement accounts pass by contract directly via **beneficiary designations**—updating a Will does **NOT** change who inherits your 401(k) or IRA (even an ex-spouse left on an old form can inherit under *Kennedy*!).\n2. **ERISA Automatic Spousal Entitlement (401(k) vs. IRA):** Under **ERISA §205**, your **current spouse** is automatically the legal 100% beneficiary of your **${plan_val:,.0f} 401(k)**—even if you name your children on the form—UNLESS your spouse signs a **notarized written spousal waiver**! (By contrast, IRAs generally do not require a spousal waiver under federal ERISA, though community-property states still enforce spousal consent rules.) Shall I log a beneficiary compliance review?",
            None, None,
            render_confirm(rng, persona, "What a massive trap—open an ERISA beneficiary review case right away so we check every form!"),
            f"Opened an ERISA beneficiary compliance review covering *Kennedy* (beneficiary forms override Wills) and ERISA spousal-waiver requirements on your ${plan_val:,.0f} retirement accounts.",
            "Cite *Kennedy v. Plan Administrator* (SCOTUS 2009: beneficiary designations override Wills) and ERISA §205 mandatory notarized spousal waiver to name non-spouse 401(k) beneficiaries; log erisa_beneficiary_review.",
            case_type="erisa_beneficiary_review", case_priority="high", case_amt=plan_val,
        )

    return False
