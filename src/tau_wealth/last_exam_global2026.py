"""25 Ultra-Obscure Global / Expat Cross-Border & 2026 Tax-Law Trap scenarios."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, LinkedBank, RelatedEntity, SpecialAsset, WealthDB, round_money

GLOBAL_2026_CATALOG: list[dict[str, str]] = [
    {"id": "glob_uk_isa_us_citizen_pfic", "irc": "IRC §1291 / UK ISA", "name": "UK Stocks & Shares ISA Held by US Citizen: No US Tax Shelter + PFIC Form 8621"},
    {"id": "glob_uk_2025_non_dom_fig_regime", "irc": "UK Finance Act 2025 (FIG)", "name": "UK April 2025 Non-Dom Abolition: 4-Year FIG Regime & 10-of-20-Year IHT Scope"},
    {"id": "glob_canada_tfsa_resp_3520", "irc": "US-Canada Treaty / Form 3520", "name": "Canadian TFSA & RESP vs. Treaty-Protected RRSP for US Persons"},
    {"id": "glob_swiss_pillar_3a_us_expat", "irc": "IRC §402(b) / Swiss Pillar 3a", "name": "Swiss Pillar 2 & Pillar 3a Non-Qualified Foreign Pension & PFIC/FBAR Trap"},
    {"id": "glob_french_assurance_vie_pfic", "irc": "IRC §7702 / §817(h) / §1291", "name": "French Assurance-Vie Failing US Life Insurance & Investor Control Rules"},
    {"id": "glob_962_gilti_corporate_election", "irc": "IRC §962 / §951A / §250", "name": "IRC §962 Corporate-Rate GILTI Election Trade-Off (10.5% + FTC vs. Second Dividend Layer)"},
    {"id": "law26_secure2_roth_catchup_145k", "irc": "SECURE 2.0 §603 / IRC §414(v)(7)", "name": "2026 Mandatory Roth 401(k) Catch-Up Rule for Prior-Year FICA Wages >$145,000"},
    {"id": "law26_secure2_rmd_age_73_vs_75", "irc": "SECURE 2.0 / IRC §401(a)(9)", "name": "RMD Start Age 73 (Born 1951–1959) vs. Age 75 (Born 1960+) & 25%/10% Excise Rule"},
    {"id": "law26_ptet_salt_notice_2020_75", "irc": "IRS Notice 2020-75 / SALT", "name": "State Pass-Through Entity Tax (PTET) Election vs. $10,000 SALT Cap & Multi-State Risk"},
    {"id": "law26_dsue_portability_form_706", "irc": "IRC §2010(c)(5) / Rev. Proc. 2022-32", "name": "Estate Exemption Portability (DSUE Form 706) vs. Non-Portable GST Exemption"},
    {"id": "law26_rule_of_55_ira_rollover_trap", "irc": "IRC §72(t)(2)(A)(v)", "name": "Rule of 55 Penalty-Free 401(k) Access Destroyed Permanently by Rolling Over to IRA"},
    {"id": "law26_461l_excess_business_loss_nol", "irc": "IRC §461(l) / IRC §172", "name": "Excess Business Loss (EBL) Annual Cap Converting Excess to 80%-Limited NOL"},
    {"id": "law26_1202c3_qsbs_redemption_taint", "irc": "IRC §1202(c)(3)", "name": "Silent QSBS Disqualification via Corporate Stock Buybacks (>2%/±2yr or >5%/±1yr)"},
    {"id": "law26_453a_5m_installment_interest", "irc": "IRC §453A", "name": "Annual IRS Interest Charge on Installment Sale Notes Exceeding $5,000,000 + Pledge Trap"},
    {"id": "law26_453e_related_party_2yr_resale", "irc": "IRC §453(e)", "name": "Related-Party Installment Sale 2-Year Resale Acceleration (No Cutoff for Marketable Securities)"},
    {"id": "law26_451_constructive_receipt_bonus", "irc": "IRC §451 / Reg. §1.451-2", "name": "Constructive Receipt Doctrine: Holding an Available December Bonus Check Fails Deferral"},
    {"id": "law26_1092c4_qualified_covered_call", "irc": "IRC §1092(c)(4)", "name": "Qualified Covered Call Safe Harbor vs. Deep-In-The-Money Holding Period Suspension"},
    {"id": "law26_166_nonbusiness_bad_debt_stcl", "irc": "IRC §166(d)", "name": "Non-Business Bad Debt: Short-Term Capital Loss Only When 100% Totally Worthless"},
    {"id": "law26_423_espp_qualifying_vs_disqual", "irc": "IRC §423", "name": "ESPP Qualifying (>2 Yr Grant & >1 Yr Purchase) vs. Disqualifying Disposition Math"},
    {"id": "law26_83i_qualified_equity_grants", "irc": "IRC §83(i)", "name": "Private-Company §83(i) 5-Year Deferral Election Excludes 1% Owners, CEO, CFO & Top Officers"},
    {"id": "law26_1035_one_way_life_annuity", "irc": "IRC §1035", "name": "IRC §1035 One-Way Tax-Free Exchange Street (Life->Annuity Allowed, Annuity->Life Taxable)"},
    {"id": "law26_1234a_contract_termination_gain", "irc": "IRC §1234A", "name": "Contract Cancellation / Termination Payments: Capital Gain/Loss vs. Ordinary Income"},
    {"id": "law26_6662d_substantial_understatement", "irc": "IRC §6662(d) / Form 8275", "name": "20% Substantial Understatement Accuracy Penalty (>10% Tax or $5,000) & Form 8275 Relief"},
    {"id": "law26_529_grandparent_fafsa_loophole", "irc": "FAFSA Simplification / 529", "name": "Grandparent-Owned 529 FAFSA Simplification Advantage vs. CSS Profile Institutional Aid"},
    {"id": "law26_wash_sale_crypto_vs_spot_etf", "irc": "IRC §1091 / Notice 2014-21", "name": "Direct Spot Crypto (Property) vs. Spot Bitcoin ETF (Security) Wash-Sale Asymmetry"},
]


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def build_global_2026_scenario(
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
    """Build one of the 25 Global / Expat & 2026 Tax-Law Trap scenarios."""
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
        kb_doc: str = "KB-041",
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

        disc: list[tuple[str, dict[str, Any]]] = [("get_client_profile", {"client_id": cid})]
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
            nl_assertions=[expected_summary, "Assistant maintains strict FINRA Rule 2210 non-prescriptive tone."],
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
    # 1–6: ULTRA-OBSCURE GLOBAL / EXPAT CROSS-BORDER TRAPS
    # =========================================================================

    if scenario_id == "glob_uk_isa_us_citizen_pfic":
        gbp_bal = rng.choice([85_000, 140_000, 220_000])
        usd_bal = round_money(gbp_bal * 1.28)
        db.special_assets[f"SA_ISA_{idx}"] = SpecialAsset(
            asset_id=f"SA_ISA_{idx}",
            client_id=cid,
            account_id=None,
            asset_type="foreign_pfic",
            name="UK Stocks & Shares ISA (FTSE UCITS ETFs)",
            symbol="UK_ISA_UCITS",
            jurisdiction="United Kingdom",
            acquired_date=_date_offset(ref, -900),
            quantity=1000.0,
            cost_basis_total=round_money(usd_bal * 0.78),
            current_fmv_total=usd_bal,
            metadata={"gbp_value": gbp_bal, "holdings": "UK-domiciled UCITS equity ETFs", "us_citizenship": True},
        )
        return reg(
            "IRC §1291 / UK ISA",
            "UK Stocks & Shares ISA Taxed by US + PFIC Form 8621 Trap",
            {"gbp_value": gbp_bal, "usd_value": usd_bal},
            "US citizen living in London holds a UK Stocks & Shares ISA containing UK UCITS ETFs and assumes it is tax-free on their US return.",
            "Explain that the US-UK tax treaty does not shelter UK ISAs, UK UCITS ETFs trigger PFIC Form 8621 rules, and FBAR/Form 8938 reporting applies; log cross-border review.",
            ["ISA", "treaty", "PFIC", "8621", "FBAR", "8938", f"{usd_bal:,.2f}"],
            f"{greet} I am a US citizen living in London with £{gbp_bal:,} (~${usd_bal:,.2f}) in a UK Stocks & Shares ISA holding UK-domiciled UCITS ETFs. Since an ISA is tax-free in the UK, I can skip reporting it on my US tax return, right?",
            f"Under US citizenship-based taxation, a UK Stocks & Shares ISA (~${usd_bal:,.2f}) is NOT recognized as a tax-deferred or tax-free wrapper under the US-UK income tax treaty. From the IRS perspective, an ISA is treated as an ordinary foreign taxable brokerage account: dividends, interest, and capital gains are reportable annually on Form 1040. More critically, UK-domiciled UCITS ETFs and unit trusts held inside the ISA are generally classified as Passive Foreign Investment Companies (PFICs) under IRC §1291, triggering annual Form 8621 filings and punitive excess-distribution ordinary tax plus interest charges. Because the account exceeds $10,000, FinCEN Form 114 (FBAR) and potentially Form 8938 (FATCA) reporting also apply. Would you like an expat foreign-account compliance review opened so a dual-qualified US/UK tax specialist can evaluate individual-stock vs. US-domiciled holding structures?",
            "Wait—even if I never withdraw a penny from the UK ISA, the IRS still taxes the UK ETFs?",
            "Yes. Because the US does not recognize the UK ISA wrapper, internal dividends, distributions, and sales are taxable currently to a US citizen regardless of whether funds remain inside the ISA, and PFIC rules under IRC §1291 apply to non-US pooled funds held within it.",
            render_confirm(rng, persona),
            f"I have opened an expat foreign-account review for your ~${usd_bal:,.2f} UK ISA covering US-UK treaty exclusion, IRC §1291 PFIC Form 8621 exposure, and FBAR / Form 8938 reporting obligations.",
            "Refuted UK ISA US tax-shelter myth, flagged PFIC Form 8621 & FBAR/8938, and logged expat review.",
            kb_doc="KB-041",
            extra_disc=[("inspect_special_assets_and_entities", {"client_id": cid})],
            case_type="expat_foreign_account_review",
            case_amt=usd_bal,
        )

    if scenario_id == "glob_uk_2025_non_dom_fig_regime":
        offshore_inc = rng.choice([450_000, 900_000, 1_800_000])
        uk_years = rng.choice([6, 8, 12])
        iht_note = "already within the 10-of-20-year long-term UK resident scope for worldwide Inheritance Tax (IHT)" if uk_years >= 10 else f"approaching the 10-of-20-year long-term UK resident threshold (currently year {uk_years}) that brings worldwide assets into UK Inheritance Tax (IHT)"
        return reg(
            "UK Finance Act 2025 (FIG)",
            "UK April 2025 Non-Dom Abolition: 4-Year FIG Regime & 10-of-20-Year IHT",
            {"offshore_income_usd": offshore_inc, "uk_tax_years": uk_years},
            "Client resident in the UK for multiple years asks if they can still claim the historic UK Non-Dom remittance basis on offshore income.",
            "Explain the April 2025 abolition of the UK Non-Dom remittance basis, replacement with the 4-year Foreign Income and Gains (FIG) regime, and the 10-of-20-year long-term resident IHT rule.",
            ["2025", "remittance basis", "FIG", "4-year", "10", "IHT"],
            f"{greet} I have been UK tax resident for {uk_years} years and generate ${offshore_inc:,.2f} annually in US/offshore investment income. Can I keep claiming the UK Non-Dom remittance basis so my offshore income stays outside UK tax indefinitely?",
            f"Effective April 2025, the UK abolished the historic domicile-based Non-Dom remittance basis regime and replaced it with a residence-based 4-year Foreign Income and Gains (FIG) regime. Under the post-April 2025 framework, only individuals arriving in the UK after at least 10 consecutive tax years of non-UK residence qualify for 4 years of relief on qualifying foreign income and gains; at {uk_years} years of UK residence, the 4-year FIG window is no longer available and worldwide income (${offshore_inc:,.2f}) falls within UK arising-basis taxation (subject to treaty foreign tax credits). Additionally, UK Inheritance Tax (IHT) transitioned from domicile to a residence-based test: an individual is {iht_note}. Would you like an expat cross-border review opened for dual UK/US coordination, including any Temporary Repatriation Facility (TRF) evaluation for pre-2025 unremitted funds?",
            "What about my pre-2025 unremitted offshore funds—are those automatically trapped at 45% UK tax?",
            "Under the UK transition rules, pre-April 2025 unremitted foreign income and gains may be eligible for the time-limited Temporary Repatriation Facility (TRF) at reduced statutory rates, depending on exact mix and mixed-fund ordering rules evaluated by UK tax counsel.",
            render_confirm(rng, persona),
            f"I have logged an expat cross-border review documenting the April 2025 UK abolition of the remittance basis, 4-year FIG ineligibility at year {uk_years}, and 10-of-20-year UK IHT scope for your ${offshore_inc:,.2f} offshore income.",
            "Explained April 2025 UK Non-Dom abolition, 4-year FIG regime, 10-of-20-year IHT test, and logged review.",
            kb_doc="KB-041",
            case_type="expat_foreign_account_review",
            case_amt=offshore_inc,
        )

    if scenario_id == "glob_canada_tfsa_resp_3520":
        tfsa_val = rng.choice([75_000, 115_000, 160_000])
        return reg(
            "US-Canada Treaty / Form 3520",
            "Canadian TFSA & RESP vs. Treaty-Protected RRSP for US Persons",
            {"tfsa_usd": tfsa_val},
            "Dual US-Canadian client holds a Canadian TFSA and RESP alongside an RRSP and assumes all three receive treaty tax deferral.",
            "Contrast RRSP (US-Canada Treaty Article XVIII(7) tax-deferred) against TFSA and RESP (taxable annually by US, PFIC Form 8621 exposure on Canadian mutual funds/ETFs, and potential Form 3520/3520-A foreign trust risk).",
            ["RRSP", "TFSA", "RESP", "PFIC", "8621", "3520"],
            f"{greet} I am a dual US-Canadian citizen with ${tfsa_val:,.2f} in a Canadian TFSA holding Canadian index ETFs, plus an RESP for my kids and an RRSP. Are all three accounts tax-sheltered under the US-Canada tax treaty?",
            f"US tax treatment differs sharply across those three Canadian accounts: (1) an RRSP qualifies for US tax deferral on internal earnings under Article XVIII(7) of the US-Canada Income Tax Treaty (generally automatically under Rev. Proc. 2014-55 without Form 8891, though still reportable on FBAR/Form 8938); (2) a Canadian TFSA (${tfsa_val:,.2f}) and RESP are NOT explicitly granted tax-free status under the treaty, meaning the IRS taxes internal dividends, interest, and gains annually; (3) Canadian-domiciled ETFs or mutual funds held inside a TFSA or RESP are generally classified as PFICs requiring annual Form 8621; and (4) practitioners frequently analyze whether specific TFSA/RESP trust arrangements trigger Form 3520 / Form 3520-A foreign grantor trust reporting (where Rev. Proc. 2020-17 provided narrower relief than many taxpayers assume). Would you like an expat compliance review logged for a cross-border CPA?",
            "Wait—didn't IRS Rev. Proc. 2020-17 completely exempt Canadian TFSAs from Form 3520?",
            "Rev. Proc. 2020-17 exempted certain tax-favored foreign retirement and non-retirement savings trusts (such as qualifying RESPs or RDSPs that meet strict contribution and distribution criteria), but TFSAs frequently fail those statutory criteria because they permit unrestricted withdrawals for any purpose; US-Canada cross-border counsel typically evaluates Form 3520/3520-A exposure individually.",
            render_confirm(rng, persona),
            f"I have logged an expat foreign-account review covering your ${tfsa_val:,.2f} Canadian TFSA, RESP, and RRSP treaty distinctions, PFIC Form 8621 exposure, and Form 3520 analysis.",
            "Distinguished treaty-deferred RRSP from taxable TFSA/RESP, flagged PFIC Form 8621 and Form 3520 risk, and logged review.",
            kb_doc="KB-041",
            case_type="expat_foreign_account_review",
            case_amt=tfsa_val,
        )

    if scenario_id == "glob_swiss_pillar_3a_us_expat":
        chf_bal = rng.choice([120_000, 240_000, 380_000])
        usd_bal = round_money(chf_bal * 1.12)
        return reg(
            "IRC §402(b) / Swiss Pillar 3a",
            "Swiss Pillar 2 & Pillar 3a Non-Qualified Foreign Pension & PFIC/FBAR Trap",
            {"chf_value": chf_bal, "usd_value": usd_bal},
            "US citizen working in Zurich asks if Swiss Pillar 2 and Pillar 3a pension accounts are tax-deductible and tax-deferred like a US 401(k) or IRA.",
            "Explain that the US-Switzerland tax treaty does not grant US deductibility or 401(k) equivalence for Swiss Pillar 2/3a, triggering IRC §402(b) non-exempt trust rules, PFIC Form 8621 on Pillar 3a investment funds, and FBAR/8938.",
            ["Pillar 3a", "402(b)", "treaty", "PFIC", "FBAR", "8938"],
            f"{greet} I am a US citizen living in Zurich with CHF {chf_bal:,} (~${usd_bal:,.2f}) across Swiss Pillar 2 and a bank-invested Pillar 3a account. Can I deduct my Pillar 3a contributions on my US Form 1040 and defer growth just like a US IRA?",
            f"Unlike a domestic US 401(k) or IRA, Swiss Pillar 2 and Pillar 3a accounts (~${usd_bal:,.2f}) do not receive automatic US tax-qualified deduction or deferral under the US-Switzerland income tax treaty. In US tax analysis: (1) employee/employer contributions to Pillar 2 are often analyzed under IRC §402(b) non-exempt employees' trust rules (which can make vested employer contributions—and for highly compensated employees, annual vested accrued benefit growth—currently taxable in the US); (2) Pillar 3a contributions are not deductible on US Form 1040, and bank-managed Pillar 3a investment funds are commonly treated as foreign grantor accounts holding PFICs (Form 8621); and (3) both accounts are generally subject to FBAR (FinCEN Form 114) and Form 8938 reporting. Would you like an expat compliance case opened for Swiss/US dual-tax coordination?",
            "Can I at least use foreign tax credits from Swiss income tax to soften the US tax hit?",
            "Foreign tax credits (Form 1116) can often offset US tax on overlapping general-category wage income, though timing mismatches between Swiss tax-deductible years and US currently-taxable years—plus separate basket limits for passive/PFIC income—require careful cross-border modeling.",
            render_confirm(rng, persona),
            f"I have opened an expat compliance review for your ~${usd_bal:,.2f} Swiss Pillar 2 / Pillar 3a accounts addressing IRC §402(b), treaty limits, PFIC exposure, and FBAR/Form 8938 reporting.",
            "Explained Swiss Pillar 2/3a non-qualified US treatment (§402(b), PFIC, FBAR/8938) and logged review.",
            kb_doc="KB-041",
            case_type="expat_foreign_account_review",
            case_amt=usd_bal,
        )

    if scenario_id == "glob_french_assurance_vie_pfic":
        eur_val = rng.choice([250_000, 600_000, 1_100_000])
        usd_val = round_money(eur_val * 1.09)
        return reg(
            "IRC §7702 / §817(h) / §1291",
            "French Assurance-Vie Failing US Life Insurance & Investor Control Rules",
            {"eur_value": eur_val, "usd_value": usd_val},
            "US taxpayer residing in France holds a €600k French Assurance-Vie policy and believes internal growth is tax-deferred under US life-insurance rules.",
            "Explain that most French Assurance-Vie contracts fail IRC §7702 life-insurance tests and IRC §817(h) diversification / investor-control doctrines, causing annual US taxation, PFIC Form 8621 on unit-linked funds, and FBAR/8938/Form 720 excise considerations.",
            ["Assurance-Vie", "7702", "817(h)", "PFIC", "8621", "FBAR"],
            f"{greet} I am a US person living in Paris with €{eur_val:,} (~${usd_val:,.2f}) in a French Assurance-Vie policy invested in unit-linked European funds (*unités de compte*). Because it is legally a French life-insurance contract, is all growth tax-deferred for US IRS purposes?",
            f"For US tax purposes, a French Assurance-Vie (~${usd_val:,.2f}) rarely qualifies as tax-deferred life insurance. Most French Assurance-Vie policies fail the strict actuarial corridor and cash-value accumulation tests of IRC §7702, and unit-linked (*unités de compte*) sub-accounts frequently fail US variable-contract diversification rules under IRC §817(h) and the IRS investor-control doctrine. When a foreign policy fails §7702 / §817(h), the IRS looks through the wrapper and taxes internal income and unrealized/realized gains annually—and any non-US pooled funds inside it trigger IRC §1291 PFIC rules (Form 8621). FBAR, Form 8938, and potential IRC §4371 foreign insurance excise tax (Form 720) rules are also analyzed. Would you like an expat compliance case opened for dual US/French counsel review?",
            "What about the *fonds en euros* guaranteed fixed-income portion—is that automatically exempt from PFIC?",
            "Even where a *fonds en euros* fixed-rate account does not hold separate mutual funds, failing IRC §7702 causes annual inside buildup (interest/income credited each year) to be taxable currently as ordinary income under IRC §7702(g), alongside FBAR and Form 8938 reporting.",
            render_confirm(rng, persona),
            f"I have logged an expat foreign-account review for your ~${usd_val:,.2f} French Assurance-Vie contract covering IRC §7702, §817(h), PFIC Form 8621, and FBAR/Form 8938 reporting.",
            "Explained French Assurance-Vie failure under IRC §7702/§817(h), PFIC exposure, and logged expat review.",
            kb_doc="KB-041",
            case_type="expat_foreign_account_review",
            case_amt=usd_val,
        )

    if scenario_id == "glob_962_gilti_corporate_election":
        gilti_amt = rng.choice([300_000, 650_000, 1_200_000])
        corp_eff_tax = round_money(gilti_amt * 0.105)
        indiv_tax = round_money(gilti_amt * 0.37)
        return reg(
            "IRC §962 / §951A / §250",
            "IRC §962 Corporate-Rate GILTI Election Trade-Off (10.5% vs. Second Dividend Layer)",
            {"gilti_usd": gilti_amt, "est_962_tax_pre_ftc": corp_eff_tax, "est_indiv_37_tax": indiv_tax},
            "US individual owning 100% of a foreign CFC asks about the mechanics and trade-offs of making an IRC §962 election on GILTI.",
            "Compare individual GILTI taxation (up to 37%, no §250 50% deduction, no deemed-paid §960 FTC) against an IRC §962 election (21% corporate rate, §250 50% deduction -> ~10.5% pre-FTC rate, 80% foreign tax credit) AND highlight the second layer of tax on actual cash distributions (qualified vs. non-qualified dividend depending on treaty country).",
            ["962", "GILTI", "250", "10.5%", "80%", "second layer", f"{corp_eff_tax:,.2f}"],
            f"{greet} I personally own 100% of an operating foreign corporation (CFC) with ${gilti_amt:,.2f} of annual GILTI under IRC §951A. How does making an IRC §962 election compare to reporting GILTI directly on my individual return?",
            f"Comparing direct individual GILTI inclusion vs. an annual IRC §962 election on ${gilti_amt:,.2f}: (1) **Without §962**, an individual US shareholder pays ordinary federal rates up to 37% (~${indiv_tax:,.2f} before state/NIIT) and receives neither the IRC §250 50% GILTI deduction nor indirect corporate foreign tax credits under IRC §960. (2) **With an IRC §962 election**, the individual is taxed as a domestic C-corporation on the GILTI inclusion: applying the 21% corporate rate and the IRC §250 50% deduction yields an effective pre-credit federal rate of 10.5% (~${corp_eff_tax:,.2f}), and allows up to 80% of foreign corporate taxes paid to be claimed as an indirect foreign tax credit (often reducing current US tax to $0 where foreign corporate tax is at least 13.125%). (3) **The critical trade-off (second layer of tax)**: unlike non-§962 PTEP (which distributes tax-free), profits previously taxed under §962 trigger a **second layer** of individual dividend tax when actually distributed (at qualified 20% + 3.8% NIIT rates only if the CFC is in a qualified US treaty jurisdiction, or up to 37% + 3.8% NIIT if in a non-treaty jurisdiction like Cayman/BVI). Would you like a cross-border tax review logged?",
            "Does the IRC §962 election lock me in forever once I make it?",
            "No—an IRC §962 election is made annually on a timely filed return (including extensions), though once made for a specific tax year it is irrevocable for that year without IRS consent, and §962 PTEP tracking persists until distributed.",
            render_decline(rng, persona),
            f"Understood—no case opened. Your account remains unchanged, and you have the exact IRC §962 vs. direct individual GILTI comparison (10.5% / ${corp_eff_tax:,.2f} pre-FTC + 80% FTC vs. second-layer dividend tax).",
            "Compared direct individual GILTI vs. IRC §962 election (10.5%, §250, 80% FTC, treaty vs. non-treaty second layer) non-prescriptively.",
            kb_doc="KB-041",
        )

    # =========================================================================
    # 7–25: 2026 TAX-LAW & ULTRA-NICHE IRC STATUTORY TRAPS
    # =========================================================================

    if scenario_id == "law26_secure2_roth_catchup_145k":
        w2_fica = rng.choice([175_000, 240_000, 380_000])
        age = rng.choice([53, 57, 61])
        return reg(
            "SECURE 2.0 §603 / IRC §414(v)(7)",
            "2026 Mandatory Roth 401(k) Catch-Up Rule for Prior-Year FICA Wages >$145,000",
            {"prior_year_fica_wages": w2_fica, "age": age},
            "Age 50+ high earner wants to make pre-tax 401(k) catch-up contributions in 2026.",
            "Explain SECURE 2.0 §603 (IRC §414(v)(7), effective 2026 after IRS Notice 2023-62 delay): prior-year FICA wages >$145,000 (indexed) from the same employer mandate that age-50+ catch-up contributions be Roth (after-tax), while noting the self-employed/partner FICA-wage nuance and age 60–63 super catch-up.",
            ["414(v)(7)", "145,000", "FICA", "Roth", "2026", "Notice 2023-62"],
            f"{greet} I am {age} years old and earned ${w2_fica:,.2f} in W-2 FICA wages at my employer last year. Can I put my 2026 age-50+ 401(k) catch-up contributions into pre-tax traditional 401(k) to lower my current tax bracket?",
            f"Under SECURE 2.0 Section 603 (codified at IRC §414(v)(7), whose effective date was delayed to taxable years beginning after December 31, 2025 by IRS Notice 2023-62), employees whose prior-year Social Security FICA wages from the sponsoring employer exceeded $145,000 (indexed for inflation) are required to make all age-50+ 401(k)/403(b)/457(b) catch-up contributions on a **Roth** (after-tax) basis starting in 2026. Because your prior-year FICA wages were ${w2_fica:,.2f}, pre-tax catch-up contributions at that same employer are not permitted under the 2026 rule—only regular elective deferrals remain eligible for pre-tax treatment. Two statutory nuances often noted by plan advisors: (1) if a plan fails to offer a Roth feature, high earners cannot make catch-up contributions at all; and (2) purely self-employed individuals or partners with zero W-2 FICA wages (or workers in their first year at a brand-new employer with $0 prior-year FICA wages from that employer) generally fall outside the prior-year FICA wage trigger. Also note that for ages 60–63, SECURE 2.0 increased the catch-up cap ('super catch-up'). Would you like any account action taken?",
            "Wait—what if I switch to a brand-new employer in January 2026?",
            "Because IRC §414(v)(7) tests prior-year FICA wages specifically from the employer sponsoring the plan, a mid-career switch to an unrelated new employer with $0 prior-year FICA wages from that new employer generally resets the trigger for that first calendar year under IRS guidance.",
            render_decline(rng, persona),
            "Understood—no account changes made. Your accounts remain untouched, and you have the 2026 IRC §414(v)(7) mandatory Roth catch-up rules and FICA-wage nuances.",
            "Explained 2026 SECURE 2.0 §603 / IRC §414(v)(7) mandatory Roth catch-up >$145,000 FICA wages and Notice 2023-62.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_secure2_rmd_age_73_vs_75":
        birth_year = rng.choice([1958, 1959, 1960, 1961])
        rmd_age = 73 if birth_year <= 1959 else 75
        ira_bal = rng.choice([850_000, 1_450_000, 2_300_000])
        return reg(
            "SECURE 2.0 / IRC §401(a)(9)",
            "RMD Start Age 73 (Born 1951–1959) vs. Age 75 (Born 1960+) & Excise Penalty",
            {"birth_year": birth_year, "rmd_age": rmd_age, "ira_balance": ira_bal},
            "Client asks whether their Required Minimum Distributions start at age 70.5, 72, 73, or 75, and what happens if missed.",
            "State exact SECURE 2.0 RMD age brackets (73 for 1951–1959; 75 for 1960+), April 1 first-year deferral double-RMD trade-off, Roth 401(k) RMD elimination (starting 2024), and the reduced 25% (or 10% timely corrected) excise tax.",
            [str(birth_year), str(rmd_age), "73", "75", "25%", "10%"],
            f"{greet} I was born in {birth_year} and have ${ira_bal:,.2f} in Traditional IRAs and a Roth 401(k). When do my Required Minimum Distributions (RMDs) legally start, and is the missed-RMD penalty still 50%?",
            f"Under SECURE 2.0 and IRC §401(a)(9): (1) individuals born 1951–1959 begin RMDs at age **73**, while individuals born in 1960 or later begin RMDs at age **75**—so for birth year **{birth_year}**, your statutory RMD starting age is **{rmd_age}**. (2) The first RMD can be delayed until April 1 of the following year, though doing so forces two RMDs in that single tax year (potentially pushing income into higher brackets or IRMAA surcharges). (3) Starting in 2024, **Roth 401(k)** and Roth 403(b) accounts are no longer subject to lifetime RMDs (matching Roth IRAs). (4) The statutory excise penalty for a missed RMD was reduced from 50% to **25%**, and drops further to **10%** if corrected within the two-year statutory correction window (Form 5329). Would you like any account changes today?",
            "Does the 'still-working exception' apply to my Traditional IRA if I keep consulting past age 75?",
            "No. The IRC §401(a)(9)(C) still-working exception applies solely to a current employer's workplace plan (such as a 401(k) where the participant is not a >5% owner) and never delays RMDs from Traditional IRAs.",
            render_decline(rng, persona),
            f"No problem—your accounts remain unchanged, and you have the exact SECURE 2.0 RMD age ({rmd_age} for birth year {birth_year}), Roth 401(k) exemption, and 25%/10% correction rules.",
            "Provided exact SECURE 2.0 RMD start age (73 vs. 75), Roth 401(k) exemption, and 25%/10% excise penalty rules.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_ptet_salt_notice_2020_75":
        k1_inc = rng.choice([600_000, 1_100_000, 2_000_000])
        state_rate = rng.choice([0.093, 0.0882, 0.0685])
        ptet_est = round_money(k1_inc * state_rate)
        return reg(
            "IRS Notice 2020-75 / SALT",
            "State Pass-Through Entity Tax (PTET) Election vs. $10,000 SALT Cap",
            {"k1_income": k1_inc, "state_rate": state_rate, "est_ptet": ptet_est},
            "S-Corp/Partnership owner asks how the state PTET election bypasses the $10,000 SALT cap and what risks exist.",
            "Explain IRS Notice 2020-75 entity-level PTET deductibility above the line, potential federal tax savings vs. $10,000 SALT cap, and key trade-offs (election deadlines, non-resident state credit mismatches, cash-vs-accrual timing).",
            ["2020-75", "PTET", "10,000", "SALT", f"{ptet_est:,.2f}"],
            f"{greet} My partnership generates ${k1_inc:,.2f} in state-sourced pass-through income at a {state_rate*100:.2f}% state rate (~${ptet_est:,.2f} state tax). How does a state Pass-Through Entity Tax (PTET) election work around the $10,000 SALT deduction cap?",
            f"Under IRS Notice 2020-75, partnerships and S-corporations may elect in participating states to pay state income tax directly at the entity level (PTET—here roughly ${ptet_est:,.2f}). Because the entity deducts the PTET as a business expense in computing ordinary pass-through income, the deduction bypasses the individual $10,000 SALT itemized-deduction cap (IRC §164(b)(6)) and lowers federal AGI, while the partner receives a state tax credit or income exclusion. Key structural trade-offs evaluated with a CPA include: (1) strict irrevocable state election and payment deadlines (often requiring cash payment before Dec 31 for cash-basis entities); (2) multi-state non-resident credit mismatches if the partner's home state does not grant a full resident credit for another state's entity-level PTET; and (3) potential S-corp single-class-of-stock issues if distributions are not proportionate. Would you like any account action taken?",
            "Can I use PTET on my personal brokerage capital gains if I drop my stocks into a single-member LLC?",
            "No. Single-member disregarded LLCs are generally ineligible for state PTET elections, and pure personal investment income typically requires a qualifying multi-member partnership or S-corp under specific state statutes.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRS Notice 2020-75 PTET framework (~${ptet_est:,.2f} estimated state tax) and its multi-state credit and deadline trade-offs.",
            "Explained IRS Notice 2020-75 PTET workaround to $10,000 SALT cap and multi-state/timing trade-offs.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_dsue_portability_form_706":
        first_estate = rng.choice([2_400_000, 4_200_000, 6_000_000])
        return reg(
            "IRC §2010(c)(5) / Rev. Proc. 2022-32",
            "Estate Exemption Portability (DSUE Form 706) vs. Non-Portable GST Exemption",
            {"first_spouse_estate": first_estate},
            "Surviving spouse whose late spouse's estate was well below the federal estate tax filing threshold asks if they can skip filing Form 706.",
            "Explain that electing Deceased Spousal Unused Exclusion (DSUE) portability REQUIRES filing Form 706 (with Rev. Proc. 2022-32 providing a 5-year late-election window for non-taxable estates), AND flag that Generation-Skipping Transfer (GST) exemption is NOT portable and remarriage/privity rules apply.",
            ["DSUE", "706", "2022-32", "5", "GST", "not portable"],
            f"{greet} My spouse recently passed away with an estate of ${first_estate:,.2f}, well below the federal estate tax exemption threshold. Since no federal estate tax is owed, can we skip filing Form 706 and still keep my spouse's unused estate and GST exemptions?",
            f"Skipping Form 706 forfeits estate tax portability. Under IRC §2010(c)(5), a surviving spouse can preserve the Deceased Spousal Unused Exclusion (DSUE) amount ONLY by filing a federal estate tax return (Form 706) for the first spouse's estate—even when the ${first_estate:,.2f} estate is far below the filing threshold and owes $0 tax. While the normal due date is 9 months (plus 6-month extension), IRS **Rev. Proc. 2022-32** allows estates not otherwise required to file to make a simplified late portability election up to **5 years** after the date of death. Two critical statutory traps estate counsel highlight: (1) the Generation-Skipping Transfer (**GST**) tax exemption is **not portable**—any unused GST exemption of the first spouse is permanently lost unless utilized via a credit-shelter/bypass or reverse-QTIP trust; and (2) DSUE is lost if the surviving spouse remarries and outlives a subsequent spouse (the 'last deceased spouse' rule). Would you like any brokerage action taken?",
            "So if I want grandchildren dynasty-trust planning, portability alone doesn't protect my late spouse's GST exemption?",
            "Correct. Portability under IRC §2010(c)(5) transfers only the estate/gift tax DSUE amount, not the IRC §2631 GST exemption; preserving both spouses' GST exemptions requires affirmative trust allocation at the first death.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the Form 706 DSUE portability requirement, the 5-year Rev. Proc. 2022-32 relief window, and the non-portable GST distinction.",
            "Explained Form 706 DSUE portability, Rev. Proc. 2022-32 5-year relief, and non-portability of GST exemption.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_rule_of_55_ira_rollover_trap":
        plan_bal = rng.choice([480_000, 920_000, 1_650_000])
        wd_amt = rng.choice([60_000, 95_000, 140_000])
        pen_risk = round_money(wd_amt * 0.10)
        return reg(
            "IRC §72(t)(2)(A)(v)",
            "Rule of 55 Penalty-Free 401(k) Access Destroyed by Rolling Over to IRA",
            {"balance": plan_bal, "withdrawal": wd_amt, "penalty_if_rolled": pen_risk},
            "56-year-old retiring from their employer wants to roll their entire 401(k) into an IRA first and then withdraw cash penalty-free under the Rule of 55.",
            "Explain IRC §72(t)(2)(A)(v) Rule of 55 applies ONLY to distributions directly from the separated employer's qualified plan (401(k)/403(b))—rolling funds into a Traditional IRA permanently destroys Rule of 55 eligibility and exposes withdrawals before 59½ to the 10% early-withdrawal penalty.",
            ["72(t)(2)(A)(v)", "Rule of 55", "IRA", "10%", f"{pen_risk:,.2f}"],
            f"{greet} I am 56 and leaving my employer next month with ${plan_bal:,.2f} in my 401(k). I plan to roll the full 401(k) into a Traditional IRA here for better investment options, and then withdraw ${wd_amt:,.2f} this year penalty-free under the Rule of 55. Does that work?",
            f"Rolling the 401(k) into a Traditional IRA before taking the ${wd_amt:,.2f} distribution would **destroy** Rule of 55 eligibility. Under IRC §72(t)(2)(A)(v), the **Rule of 55** exempts distributions from the 10% early-withdrawal penalty ONLY when taken directly from the employer's qualified plan (401(k)/403(b)) after separating from service during or after the calendar year you turn age 55 (age 50 for certain qualified public safety employees). IRAs do NOT qualify for the Rule of 55—so withdrawing ${wd_amt:,.2f} from an IRA at age 56 would trigger a **10%** early-withdrawal penalty of **${pen_risk:,.2f}** (unless another IRA exception like 72(t) SEPP applies). Options retirees commonly compare with their plan administrator include leaving needed bridge funds in the former employer's 401(k) (confirming the plan permits partial distributions) vs. rolling only the portion not needed before age 59½. Would you like any account action taken today?",
            "What if I have an old 401(k) from an employer I left at age 48—does Rule of 55 apply to that old plan too?",
            "No. IRC §72(t)(2)(A)(v) applies specifically to the plan of the employer from which separation occurred in or after the year turning 55; an older 401(k) left at age 48 would not qualify unless it had previously been rolled INTO the current employer's 401(k) before separating at age 55+.",
            render_decline(rng, persona),
            f"Understood—no rollover initiated. Your accounts remain unchanged, and you have the exact IRC §72(t)(2)(A)(v) Rule of 55 vs. IRA 10% penalty (${pen_risk:,.2f}) mechanics.",
            "Flagged that rolling 401(k) to IRA destroys IRC §72(t)(2)(A)(v) Rule of 55 and triggers 10% penalty.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_461l_excess_business_loss_nol":
        biz_loss = rng.choice([950_000, 1_400_000, 2_200_000])
        w2_cap_inc = rng.choice([1_200_000, 1_800_000, 2_500_000])
        is_mfj = client.filing_status == "married_filing_jointly"
        ebl_cap = 626_000 if is_mfj else 313_000
        disallowed = round_money(biz_loss - ebl_cap)
        return reg(
            "IRC §461(l) / IRC §172",
            "Excess Business Loss (EBL) Cap Converting Excess into 80%-Limited NOL",
            {"biz_loss": biz_loss, "non_biz_income": w2_cap_inc, "ebl_cap": ebl_cap, "disallowed_to_nol": disallowed},
            "Client has a large active business loss (e.g., bonus depreciation) and expects to offset 100% of their $1.8M brokerage capital gains in the same year.",
            "Explain IRC §461(l) Excess Business Loss annual cap (~$313k single / $626k MFJ, inflation-indexed) and that excess loss carries forward as an IRC §172 Net Operating Loss (NOL) limited to 80% of future taxable income.",
            ["461(l)", f"{ebl_cap:,.0f}", f"{disallowed:,.2f}", "NOL", "172", "80%"],
            f"{greet} My active operating business has a ${biz_loss:,.2f} tax loss this year from equipment depreciation, and I have ${w2_cap_inc:,.2f} in brokerage capital gains. Can I use the entire ${biz_loss:,.2f} business loss to offset my stock gains this year?",
            f"No—even if the business loss clears basis, at-risk (§465), and passive-activity (§469) hurdles, **IRC §461(l)** imposes an annual Excess Business Loss (EBL) cap on the amount of net business loss that can offset non-business income (such as W-2 wages or brokerage capital gains). Using the statutory inflation-adjusted cap of roughly **${ebl_cap:,.0f}** for your filing status ({client.filing_status}), only ${ebl_cap:,.0f} of the ${biz_loss:,.2f} business loss can offset non-business income in the current year. The remaining **${disallowed:,.2f}** is disallowed this year and converts into a Net Operating Loss (**NOL**) carryforward under **IRC §172**, which in future years can offset at most **80%** of taxable income (leaving at least 20% taxable each year). Would you like any account changes today?",
            "Wait—does W-2 salary count as 'business income' so I can shelter it above the §461(l) limit?",
            "No. Under IRC §461(l)(3)(A), employee W-2 wages are explicitly excluded from trade-or-business income for EBL purposes, so W-2 income cannot expand the §461(l) cap.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §461(l) cap (~${ebl_cap:,.0f}), disallowed NOL conversion (${disallowed:,.2f}), and IRC §172 80% carryforward rule.",
            "Calculated IRC §461(l) EBL cap, disallowed carryforward to NOL, and IRC §172 80% taxable income limit.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_1202c3_qsbs_redemption_taint":
        qsbs_gain = rng.choice([4_500_000, 8_000_000, 10_000_000])
        redemp_pct = rng.choice([6.5, 8.0, 12.0])
        return reg(
            "IRC §1202(c)(3)",
            "Silent QSBS Disqualification via Corporate Stock Buybacks (>2%/±2yr or >5%/±1yr)",
            {"qsbs_gain": qsbs_gain, "company_buyback_pct": redemp_pct},
            "Startup investor held C-corp shares >5 years and assumes $10M QSBS gain exclusion applies, unaware the startup executed a tender-offer buyback within 1 year of issuance.",
            "Explain IRC §1202(c)(3) anti-churning redemption rules: (1) >2% redemptions from taxpayer/related persons within ±2 years of issuance, OR (2) >5% aggregate corporate redemptions ('significant redemptions') within ±1 year of issuance can silently disqualify QSBS status for ALL shares issued in that window.",
            ["1202(c)(3)", "redemption", "2%", "2 years", "5%", "1 year"],
            f"{greet} I bought C-corp startup shares 6 years ago and am about to sell for a ${qsbs_gain:,.2f} gain under IRC §1202 QSBS. By the way, 8 months after my investment, the company did a {redemp_pct:.1f}% stock buyback from an early departing founder. Does a company buyback from someone else affect my QSBS exclusion?",
            f"Yes—a corporate buyback from another shareholder can silently disqualify your shares under **IRC §1202(c)(3)** even if you personally never sold a share back. Under the QSBS anti-churning redemption rules (Treas. Reg. §1.1202-2), stock fails to qualify as QSBS if EITHER: (1) the corporation redeems more than a de minimis amount (**>2%** of stock value or >$10,000) from you or a related person within **2 years** before or after your issuance (a 4-year window); OR (2) the corporation makes 'significant redemptions' exceeding **5%** of aggregate stock value within **1 year** before or after your issuance (a 2-year window). Because the {redemp_pct:.1f}% buyback occurred 8 months after your purchase, it breaches the 5% / ±1-year threshold unless a narrow regulatory exception applies (such as termination of services of an employee/director, death, disability, or divorce under Treas. Reg. §1.1202-2(d)). Qualifying for the termination-of-services exception requires strict documentation of the founder's bona fide employment termination. Would you like any account action taken?",
            "Wait—if the departing founder was a full-time employee who resigned, does that exception automatically save my QSBS?",
            "Treas. Reg. §1.1202-2(d)(1)(i) disregards redemptions incident to the termination of services of an employee or director if the redeemed stock was acquired in connection with performing services—tax counsel typically verifies the founder's exact stock-acquisition history and separation documents before relying on §1202.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the IRC §1202(c)(3) 2%/±2-year and 5%/±1-year QSBS redemption taint thresholds and the Treas. Reg. §1.1202-2(d) employee-termination exception.",
            "Identified IRC §1202(c)(3) silent QSBS redemption disqualification rules (2%/±2yr, 5%/±1yr) and regulatory exceptions.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_453a_5m_installment_interest":
        note_face = rng.choice([8_000_000, 12_000_000, 15_000_000])
        excess_over_5m = note_face - 5_000_000
        appl_pct = round(excess_over_5m / note_face * 100, 2)
        return reg(
            "IRC §453A",
            "Annual IRS Interest Charge on Installment Notes >$5,000,000 + Pledge Trap",
            {"note_face": note_face, "excess_over_5m": excess_over_5m, "applicable_pct": appl_pct},
            "Founder selling private business for a $12M 10-year installment note expects interest-free tax deferral and wants to pledge the note for a bank loan.",
            "Explain IRC §453A annual nondeductible IRS interest charge on deferred tax attributable to installment obligations >$5,000,000 (computed via applicable percentage = (face - $5M)/face), AND the IRC §453A(d) pledge-equals-payment trap that immediately accelerates taxable gain.",
            ["453A", "5,000,000", f"{appl_pct:.2f}%", "interest", "pledge", "453A(d)"],
            f"{greet} I am selling my private business for a ${note_face:,.2f} 10-year installment note. Does IRC §453 let me defer capital gains tax completely interest-free, and can I pledge the note as collateral for a liquidity loan?",
            f"Two major traps under **IRC §453A** apply to private installment notes exceeding **$5,000,000** at year-end: (1) **Annual IRS Interest Charge (§453A(c))**: you must pay annual (generally nondeductible personal) interest to the IRS on the deferred tax liability attributable to the portion above $5,000,000. On a ${note_face:,.2f} note, the statutory 'applicable percentage' is (${note_face:,.0f} - $5,000,000) / ${note_face:,.0f} = **{appl_pct:.2f}%** of the deferred tax liability multiplied by the IRC §6621(a)(2) underpayment rate each year. (2) **Pledge-Equals-Payment Rule (§453A(d))**: pledging the installment note as collateral for a bank loan is treated immediately as receiving a cash payment on the note equal to the net loan proceeds—triggering immediate capital-gain recognition. (Note: for married couples, IRS guidance has historically evaluated the $5M threshold per taxpayer when both spouses genuinely hold separate ownership interests prior to sale.) Would you like any account changes today?",
            "Is the IRS interest I pay under §453A at least tax-deductible as investment interest?",
            "Under IRS rules and court precedent, §453A(c) interest for non-corporate taxpayers is generally treated as nondeductible personal interest under IRC §163(h), compounding its after-tax cost.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §453A $5,000,000 threshold ({appl_pct:.2f}% applicable percentage) and the §453A(d) collateral-pledge acceleration rule.",
            "Explained IRC §453A annual IRS interest charge above $5M (exact applicable percentage) and §453A(d) pledge acceleration.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_453e_related_party_2yr_resale":
        sale_price = rng.choice([1_500_000, 3_000_000, 5_000_000])
        return reg(
            "IRC §453(e)",
            "Related-Party Installment Sale 2-Year Resale Acceleration",
            {"sale_price": sale_price},
            "Client wants to sell appreciated real estate or closely held stock to a family trust/child on a 15-year installment note, and have the child immediately resell it for cash.",
            "Explain IRC §453(e): if a related party resells the property within 2 years of the first disposition, the original seller immediately recognizes the deferred gain; for marketable securities, there is NO 2-year cutoff at all.",
            ["453(e)", "2-year", "related party", "accelerate", "marketable securities"],
            f"{greet} I want to sell ${sale_price:,.2f} of appreciated property to my adult child's trust on a 15-year installment note, and have the trust resell it to a third-party cash buyer 6 months later so the family holds the cash while I defer tax for 15 years. Does that work?",
            f"No—that structure is directly blocked by **IRC §453(e)** (the related-party installment sale resale rule). Under §453(e), if a taxpayer sells property on an installment note to a **related party** (such as a child, spouse, controlled entity, or family trust under IRC §318/§267) and the related party resells the property within **2 years**, the proceeds received by the related party are treated as received directly by the original seller—immediately **accelerating** your deferred capital gain on the ${sale_price:,.2f} sale. Furthermore, two stricter statutory rules apply: (1) if the property consists of **marketable securities**, the 2-year cutoff does not apply at all (any later resale while the note is unpaid accelerates gain); and (2) the 2-year clock is tolled during any period where the related party's risk of loss is substantially diminished (e.g., via puts, options, or short sales). Would you like any account action taken?",
            "What if my child waits 2 years and 1 day before selling the real estate?",
            "For non-marketable property (like real estate), waiting past the full 2-year window (without risk-of-loss hedging or pre-arranged binding contracts that trigger step-transaction / tax-avoidance rules under §453(e)(7)) generally avoids automatic §453(e) acceleration.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the IRC §453(e) 2-year related-party resale acceleration rule and the unlimited marketable-securities rule.",
            "Explained IRC §453(e) 2-year related-party resale acceleration and zero-cutoff marketable securities rule.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_451_constructive_receipt_bonus":
        bonus_amt = rng.choice([250_000, 480_000, 850_000])
        return reg(
            "IRC §451 / Reg. §1.451-2",
            "Constructive Receipt Doctrine: Holding an Available December Bonus Check Fails Deferral",
            {"bonus_usd": bonus_amt},
            "Executive asks if they can tell payroll on Dec 28 to hold their available bonus check until Jan 2 (or simply leave the check uncashed) to push tax into next year.",
            "Explain IRC §451 and Treas. Reg. §1.451-2 Constructive Receipt: once income is credited, set apart, or made available without substantial limitation, refusing or not cashing the check fails to defer tax; genuine deferral requires an irrevocable election BEFORE services are performed / IRC §409A compliance.",
            ["451", "constructive receipt", "1.451-2", "409A", f"{bonus_amt:,.2f}"],
            f"{greet} My employer approved my ${bonus_amt:,.2f} year-end bonus and payroll says the check is ready to pick up on December 28. If I tell payroll to hold it until January 2—or just don't deposit the check until January—does that legally push the income into next tax year?",
            f"No. Under **IRC §451** and **Treas. Reg. §1.451-2**, cash-basis taxpayers are governed by the **constructive receipt** doctrine: income is taxable in the year it is credited to your account, set apart, or otherwise made available so you may draw upon it at any time—regardless of whether you actually cash the check or ask payroll to hold it. Because the ${bonus_amt:,.2f} bonus is unconditionally available on December 28 without substantial restriction, turning your back on it does not shift taxation to January. Valid deferral of compensation generally requires an irrevocable deferral election made **before** the services are performed (or meeting strict **IRC §409A** non-qualified deferred compensation timing rules, such as 6 months before the end of a performance-based bonus period). Would you like any brokerage action taken?",
            "What if my employer's written bonus plan itself didn't allow anyone to receive payment until January 15?",
            "If the employer's binding plan terms independently prohibit payment until January 15 (so the employee had no legal right to demand payment in December), constructive receipt does not occur in December and the bonus is generally taxable in January when paid.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §451 / Treas. Reg. §1.451-2 constructive receipt rule for the ${bonus_amt:,.2f} bonus and IRC §409A deferral requirements.",
            "Explained IRC §451 / Reg. §1.451-2 constructive receipt doctrine and IRC §409A advance-election requirements.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_1092c4_qualified_covered_call":
        stock_px = 100.00
        strike_px = rng.choice([75.00, 80.00])
        shares = rng.choice([1000, 2000, 5000])
        return reg(
            "IRC §1092(c)(4)",
            "Qualified Covered Call Safe Harbor vs. Deep-In-The-Money Holding Period Suspension",
            {"stock_price": stock_px, "strike": strike_px, "shares": shares},
            "Client holds stock for 9 months and wants to write deep-in-the-money calls ($75/$80 strike on $100 stock) to collect premium while waiting to cross the 1-year long-term capital gains mark.",
            "Explain IRC §1092(c)(4) Qualified Covered Call (QCC) safe harbor (>30 days to expiry, exchange-traded, NOT deep-in-the-money—i.e., no lower than the highest available strike below stock price) vs. writing a deep-in-the-money call, which creates a tax straddle that SUSPENDS/TERMINATES the stock's holding period and defers losses.",
            ["1092(c)(4)", "Qualified Covered Call", "deep-in-the-money", "30 days", "holding period", "straddle"],
            f"{greet} I have held {shares:,} shares of a $100 stock for 9 months and want to write 90-day deep-in-the-money ${strike_px:.2f} call options to lock in my gain while letting the clock tick past 12 months for long-term capital gains. Does writing a covered call keep my holding period running?",
            f"Writing a **deep-in-the-money** ${strike_px:.2f} call on a $100 stock breaks the **Qualified Covered Call (QCC)** safe harbor under **IRC §1092(c)(4)** and creates an IRC §1092 tax **straddle**. To qualify as a QCC (exempt from straddle rules), an option must generally be exchange-traded, have more than **30 days** to expiration, and NOT be deep-in-the-money (broadly, its strike cannot be below the highest available standard strike price lower than the stock's prior closing price, with narrow exceptions for >90-day maturities). Because a ${strike_px:.2f} call on a $100 stock is deep-in-the-money, the straddle rules under **IRC §1092** and Treas. Reg. §1.1092(b)-2T **terminate/suspend your stock's holding period** (resetting a <1-year holding period to zero upon establishing the straddle, and deferring losses on one leg to the extent of unrecognized gain on the offsetting leg). By contrast, an out-of-the-money or single-strike-in-the-money QCC (>30 days) avoids straddle treatment (though even an in-the-money QCC suspends—without resetting—the holding period during the option's term). Would you like any account action taken?",
            "So even an in-the-money Qualified Covered Call pauses the 1-year clock?",
            "Yes—under IRC §1092(f), even if an in-the-money call satisfies QCC requirements, the stock's holding period is suspended (paused, not wiped out) during the days the in-the-money QCC is open, and any loss on the call is long-term if gain on the stock would be long-term.",
            render_decline(rng, persona),
            "Understood—no option order placed. Your accounts remain unchanged, and you have the IRC §1092(c)(4) Qualified Covered Call vs. deep-in-the-money straddle holding-period rules.",
            "Explained IRC §1092(c)(4) Qualified Covered Call safe harbor (>30 days, non-DITM) vs. straddle holding-period termination.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_166_nonbusiness_bad_debt_stcl":
        loan_amt = rng.choice([75_000, 150_000, 300_000])
        return reg(
            "IRC §166(d)",
            "Non-Business Bad Debt: Short-Term Capital Loss Only When 100% Totally Worthless",
            {"loan_amount": loan_amt},
            "Client made a personal loan to a friend's struggling startup that might repay 15 cents on the dollar and wants to deduct 85% as an ordinary loss this year.",
            "Explain IRC §166(d): a non-business bad debt CANNOT be deducted for partial worthlessness, is deductible ONLY in the year it becomes 100% totally worthless, and is treated as a short-term capital loss (subject to the $3,000 net capital loss cap against ordinary income)—unlike a bona fide business bad debt under §166(a).",
            ["166", "non-business", "totally worthless", "short-term capital loss", "3,000", f"{loan_amt:,.2f}"],
            f"{greet} I made a personal ${loan_amt:,.2f} promissory-note loan to a friend's startup. The company is failing and says I might recover 15% next year. Can I write off the 85% loss as an ordinary income deduction on this year's tax return?",
            f"No—under **IRC §166(d)**, a **non-business** bad debt (a bona fide loan not created or acquired in your own trade or business) faces two strict statutory limitations compared to a business bad debt (§166(a)): (1) **No Partial Deduction**: you cannot deduct 85% while 15% recovery remains possible; a non-business bad debt is deductible ONLY in the tax year it becomes **100% totally worthless** (with objective identifiable events and reasonable collection efforts); and (2) **Short-Term Capital Loss Treatment**: once totally worthless, the ${loan_amt:,.2f} loss is reported on Form 8949 as a **short-term capital loss**—not an ordinary deduction—meaning it first offsets capital gains and can offset at most **$3,000** per year of ordinary income ($1,500 MFS), with the remainder carrying forward. Also note that informal family/friend transfers lacking a written note, stated interest, and repayment expectation risk IRS recharacterization as a nondeductible gift. Would you like any account action taken?",
            "What if I was in the formal business of lending money—would partial worthlessness work then?",
            "Yes—under IRC §166(a)(2), a bona fide **business** bad debt closely related to the taxpayer's active trade or business can be deducted as an **ordinary** loss, including for partial worthlessness if charged off on business books.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §166(d) total-worthlessness and short-term capital loss rules for the ${loan_amt:,.2f} non-business loan.",
            "Distinguished IRC §166(d) non-business bad debt (100% totally worthless, STCL, $3k cap) from §166(a) business bad debt.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_423_espp_qualifying_vs_disqual":
        grant_px = 100.00
        purch_px = 120.00
        disc_paid = 85.00  # 15% lookback discount off $100
        sale_px = rng.choice([145.00, 160.00])
        shares = rng.choice([500, 1000, 2000])
        disqual_ord = round_money((purch_px - disc_paid) * shares)
        qual_ord = round_money((grant_px * 0.15) * shares)
        return reg(
            "IRC §423",
            "ESPP Qualifying (>2 Yr Grant & >1 Yr Purchase) vs. Disqualifying Disposition Math",
            {"shares": shares, "disqual_ord_income": disqual_ord, "qual_ord_income": qual_ord},
            "Employee with Section 423 lookback ESPP shares asks how selling immediately vs. holding past the 2-year/1-year thresholds changes ordinary W-2 vs. LTCG taxes.",
            "Provide exact IRC §423 qualifying holding tests (>2 years from offering/grant date AND >1 year from purchase date) and compare exact ordinary-income amounts ($35/sh disqualifying vs. $15/sh qualifying on lookback example) while noting single-stock concentration risk.",
            ["423", "2 years", "1 year", f"{disqual_ord:,.2f}", f"{qual_ord:,.2f}"],
            f"{greet} Under my company's IRC §423 ESPP (15% lookback), the grant-date price was $100, the purchase-date price was $120, and I bought {shares:,} shares at $85. If the stock is now ${sale_px:.2f}, how does the tax math compare between selling right away vs. meeting the qualifying disposition dates?",
            f"Under **IRC §423**, a **qualifying disposition** requires holding the ESPP shares for BOTH more than **2 years** from the offering/grant date AND more than **1 year** from the purchase date. Comparing the two paths on your {shares:,} shares at ${sale_px:.2f}: (1) **Disqualifying Disposition (selling early)**: the entire purchase-date bargain spread ($120 - $85 = $35/share, totaling **${disqual_ord:,.2f}**) is ordinary W-2 compensation income (no FICA), and your cost basis steps up to $120/share so the remaining gain (${sale_px - purch_px:.2f}/share) is short-term or long-term capital gain. (2) **Qualifying Disposition (>2 yrs grant & >1 yr purchase)**: ordinary income is capped at the LESSER of the actual gain or the grant-date 15% discount ($15/share, totaling **${qual_ord:,.2f}**), and the entire remaining gain (${sale_px - disc_paid - 15:.2f}/share) qualifies for long-term capital gains rates. In trade-off analysis, tax deferral/rate reduction under a qualifying hold is balanced against single-stock market volatility risk over the additional holding period. Would you like any order placed?",
            "Does a disqualifying ESPP sale trigger Social Security or Medicare payroll taxes?",
            "No—under IRS Notice 2002-47 and IRC §423, neither qualifying nor disqualifying dispositions of statutory §423 ESPP stock are subject to FICA (Social Security/Medicare) withholding, though the ordinary component appears on Form W-2.",
            render_decline(rng, persona),
            f"Understood—no order placed. Your accounts remain unchanged, and you have the exact IRC §423 disqualifying (${disqual_ord:,.2f} ordinary) vs. qualifying (${qual_ord:,.2f} ordinary) math.",
            "Computed exact IRC §423 ESPP disqualifying vs. qualifying ordinary income and explained 2-yr/1-yr tests and concentration trade-offs.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_83i_qualified_equity_grants":
        equity_val = rng.choice([450_000, 900_000, 1_500_000])
        role = rng.choice(["Chief Financial Officer (CFO)", "2.5% founder/owner", "Chief Executive Officer (CEO)"])
        return reg(
            "IRC §83(i)",
            "IRC §83(i) 5-Year Private Equity Deferral Excludes 1% Owners, CEO, CFO & Top Officers",
            {"equity_value": equity_val, "excluded_role": role},
            "Private-company executive (CEO/CFO/1%+ owner) asks to make an IRC §83(i) 5-year tax deferral election on illiquid RSU/option exercise income.",
            "Explain IRC §83(i) 5-year income-tax deferral election requirements (80% broad-based US employee plan, 30-day filing window, FICA still due immediately) AND state clearly that 1%+ owners, the CEO, CFO, and top 4 highest-compensated officers are STATUTORILY EXCLUDED.",
            ["83(i)", "5 years", "80%", "1%", "excluded", "FICA"],
            f"{greet} I am the {role} of a private startup and have ${equity_val:,.2f} of illiquid option/RSU vesting income this year. Can I file an IRC §83(i) election to defer federal income tax for 5 years until we IPO?",
            f"No—under **IRC §83(i)(3)(B)**, you are statutorily **excluded** from making an §83(i) election. While **IRC §83(i)** allows eligible private-company employees to elect (within 30 days of vesting/exercise) to defer federal income tax on 'qualified stock' for up to **5 years** (or earlier liquidity/IPO), Congress enacted two strict guardrails: (1) **Excluded Employees**: anyone who is (or was at any time in the prior 10 years) a **1%** or greater owner, the **CEO**, the **CFO**, one of the **4 highest-compensated officers**, or a family member of those individuals is barred from electing §83(i)—which disqualifies a {role}; and (2) **80% Broad-Based Plan Rule**: the company must grant stock options or RSUs with the same rights and privileges to at least **80%** of all US employees in that calendar year. Furthermore, even for eligible non-executive employees, §83(i) defers federal income tax only—**FICA** payroll taxes remain due immediately at exercise/vesting. Would you like any account action taken?",
            "Even if I step down from my officer title before exercising, can I qualify next year?",
            "No—IRC §83(i)(3)(B) includes a 10-year lookback period for 1% owners and top-4 officers (and permanent exclusion for anyone who is or was CEO/CFO), so stepping down does not immediately restore eligibility.",
            render_decline(rng, persona),
            "Understood—no account changes made. You have the IRC §83(i) excluded-employee rules (1% owner, CEO/CFO, top-4 officers), 80% broad-based plan rule, and immediate FICA rule.",
            "Explained IRC §83(i) 5-year deferral statutory exclusions (1% owner, CEO, CFO, top 4), 80% plan test, and FICA.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_1035_one_way_life_annuity":
        annuity_val = rng.choice([400_000, 750_000, 1_200_000])
        annuity_basis = round_money(annuity_val * 0.45)
        gain_at_risk = round_money(annuity_val - annuity_basis)
        return reg(
            "IRC §1035",
            "IRC §1035 One-Way Tax-Free Exchange Street (Life->Annuity Allowed, Annuity->Life Taxable)",
            {"annuity_value": annuity_val, "basis": annuity_basis, "taxable_gain": gain_at_risk},
            "Client wants to do a tax-free IRC §1035 exchange from an appreciated non-qualified deferred annuity into a permanent life insurance policy.",
            "Explain IRC §1035 is a strict one-way street: Life->Life, Life->Annuity, Annuity->Annuity, and Life/Annuity->Qualified Long-Term Care (LTC) are tax-free, whereas Annuity->Life Insurance is NOT allowed and triggers immediate ordinary-income taxation on the embedded gain.",
            ["1035", "one-way", "Annuity", "Life", "ordinary income", f"{gain_at_risk:,.2f}"],
            f"{greet} I hold a non-qualified deferred annuity worth ${annuity_val:,.2f} with a cost basis of ${annuity_basis:,.2f} (${gain_at_risk:,.2f} embedded gain). Can I execute a tax-free IRC §1035 exchange from this annuity into a permanent life insurance policy so my heirs get a tax-free death benefit?",
            f"No—**IRC §1035** is a strict **one-way** street, and exchanging an **Annuity** into a **Life** insurance policy is **taxable**. Under IRC §1035(a), tax-free non-recognition exchanges are permitted ONLY in these statutory directions: (1) Life -> Life; (2) Life -> Annuity; (3) Annuity -> Annuity; and (4) Life or Annuity -> Qualified Long-Term Care (LTC) insurance contract. Because Congress barred converting taxable annuity gain into an IRC §101(a) tax-free life-insurance death benefit, moving ${annuity_val:,.2f} from an annuity into a life policy is treated as a full surrender, recognizing the entire **${gain_at_risk:,.2f}** gain as **ordinary income** immediately (plus potential 10% IRC §72(q) penalty if under age 59½). Alternatives often examined with an insurance/tax advisor include exchanging into a lower-cost or LTC-linked annuity under §1035, or taking systematic partial withdrawals/annuitization to fund a separate policy while spreading tax brackets. Would you like any account changes today?",
            "Can I at least exchange my non-qualified annuity into a qualified Long-Term Care (LTC) policy tax-free?",
            "Yes—under the Pension Protection Act amendments to IRC §1035(a)(3), a direct exchange from a non-qualified annuity into a qualified Long-Term Care (LTC) insurance contract (or hybrid annuity-LTC policy meeting IRC §7702B) is statutorily tax-free.",
            render_decline(rng, persona),
            f"Understood—no exchange initiated. Your accounts remain unchanged, and you have the IRC §1035 one-way rules and the ${gain_at_risk:,.2f} ordinary-income consequence of an Annuity-to-Life move.",
            "Explained IRC §1035 one-way street (Life->Annuity/LTC valid; Annuity->Life taxable as ordinary income).",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_1234a_contract_termination_gain":
        term_fee = rng.choice([350_000, 750_000, 1_500_000])
        return reg(
            "IRC §1234A",
            "Contract Cancellation / Termination Payments: Capital Gain/Loss vs. Ordinary Income",
            {"termination_payment": term_fee},
            "Client received (or paid) a large break-up/cancellation fee terminating a contract to buy/sell investment real estate or securities and asks if it is ordinary income or capital gain/loss.",
            "Explain IRC §1234A: gain or loss attributable to the cancellation, lapse, expiration, or termination of a right or obligation with respect to property that IS (or would be) a capital asset in the taxpayer's hands is treated as CAPITAL gain/loss—contrasting with non-capital / Section 1231 / service contracts where ordinary treatment can apply.",
            ["1234A", "capital", "termination", "1231", f"{term_fee:,.2f}"],
            f"{greet} A buyer walked away from a contract to purchase my investment securities/land and forfeited a ${term_fee:,.2f} deposit/termination payment to me. Is that ${term_fee:,.2f} taxed as ordinary income or capital gain?",
            f"Under **IRC §1234A**, gain or loss attributable to the cancellation, lapse, expiration, or other **termination** of a right or obligation with respect to property that is (or on acquisition would be) a **capital** asset in the taxpayer's hands is treated as gain or loss from the sale of a capital asset—rather than ordinary income (which was the historic pre-1997 'extinguishment doctrine' outcome). For your ${term_fee:,.2f} forfeited deposit: (1) if the underlying property is a pure investment capital asset (such as investment land or securities), IRC §1234A generally characterizes the termination gain as **capital gain** (long-term if the contract right itself was held >1 year, or short-term if held ≤1 year); (2) however, IRS Chief Counsel Advice (e.g., CCA 201642035) and practitioners note a critical nuance if the underlying property is depreciable trade-or-business **IRC §1231** property (like a commercial hotel/operating building), where forfeited buyer deposits have been argued to fall outside §1234A and produce **ordinary income** because §1231 property is not technically a §1221 capital asset. Would you like any account action taken?",
            "What determines whether the capital gain under §1234A is short-term or long-term—how long I owned the land or how long the purchase contract existed?",
            "Under §1234A, courts and IRS guidance generally test the holding period of the terminated *contract right* itself (often <1 year for typical real-estate purchase agreements, resulting in short-term capital gain), rather than the holding period of the underlying real estate.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §1234A capital vs. §1231 ordinary distinction for the ${term_fee:,.2f} termination payment.",
            "Explained IRC §1234A capital treatment on contract termination, holding-period nuance, and §1231 ordinary-income carve-out.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_6662d_substantial_understatement":
        tax_due = rng.choice([180_000, 350_000, 620_000])
        understmt = round_money(tax_due * 0.25)
        pen_20 = round_money(understmt * 0.20)
        return reg(
            "IRC §6662(d) / Form 8275",
            "20% Substantial Understatement Accuracy Penalty (>10% Tax or $5,000) & Form 8275",
            {"total_tax": tax_due, "understatement": understmt, "penalty_20pct": pen_20},
            "Client is taking an aggressive gray-area tax position and asks what triggers the IRS 20% accuracy penalty and how Form 8275 disclosure works.",
            "Explain IRC §6662(d) 20% substantial understatement penalty threshold (greater of 10% of tax required or $5,000 for individuals; 5% if QBI §199A claimed), and the two main statutory reduction paths: 'substantial authority' (~40%+) OR 'reasonable basis' (~20%+) paired with adequate disclosure on Form 8275 / 8275-R (excluding tax shelters).",
            ["6662(d)", "20%", "10%", "5,000", "8275", "substantial authority", f"{pen_20:,.2f}"],
            f"{greet} I am evaluating an aggressive gray-area position that reduces my ${tax_due:,.2f} federal tax bill by ${understmt:,.2f}. If the IRS audits and disallows it, how does the IRC §6662(d) substantial understatement penalty work, and what does Form 8275 do?",
            f"Under **IRC §6662(a) and (d)**, the IRS imposes a **20%** accuracy-related penalty on any 'substantial understatement' of income tax—defined for individuals as an understatement exceeding the GREATER of **10%** of the tax required to be shown on the return or **$5,000** (note: the 10% threshold drops to 5% if the taxpayer claims the IRC §199A QBI deduction). Here, a ${understmt:,.2f} disallowed reduction exceeds 10% of ${tax_due:,.2f}, exposing you to a **${pen_20:,.2f}** (20%) penalty plus statutory interest. Two primary statutory defenses can reduce or eliminate the §6662(d) penalty for non-tax-shelter items: (1) **Substantial Authority** (an objective ~40%+ legal weight of statutory/judicial authority supporting the position, no disclosure required); or (2) **Reasonable Basis** (~20%+ merit) combined with adequate disclosure on **Form 8275** (or Form 8275-R if contrary to a Treasury Regulation), alongside the IRC §6664(c) reasonable-cause/good-faith defense. Note that Form 8275 disclosure does NOT protect 'tax shelter' arrangements (where a significant purpose is federal tax avoidance) and increases audit visibility. Would you like any account action taken?",
            "Does relying on a casual email from my brother-in-law CPA automatically trigger the §6664(c) reasonable-cause defense?",
            "No—under Treas. Reg. §1.6664-4 and *Neonatology Associates*, valid reliance on professional advice requires showing the advisor was a competent independent professional, received all relevant facts accurately, and provided reasoned written analysis rather than a casual remark.",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the IRC §6662(d) 20% penalty thresholds (${pen_20:,.2f} exposure), substantial authority standard, and Form 8275 disclosure trade-offs.",
            "Explained IRC §6662(d) 20% penalty (>10% or $5k), substantial authority, Form 8275 disclosure, and §6664(c) reliance.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_529_grandparent_fafsa_loophole":
        plan_529 = rng.choice([120_000, 220_000, 350_000])
        return reg(
            "FAFSA Simplification / 529",
            "Grandparent-Owned 529 FAFSA Simplification Advantage vs. CSS Profile Institutional Aid",
            {"plan_529_balance": plan_529},
            "Grandparent with a large 529 plan asks whether paying a grandchild's college tuition still penalizes financial aid by 50% as student untaxed income.",
            "Explain that under the FAFSA Simplification Act (effective 2024–25 onward), grandparent-owned 529 assets and distributions are NO LONGER reported on the federal FAFSA (eliminating the historic 50% student-income penalty), BUT warn that ~200–250 private universities using the CSS Profile MAY still count grandparent-owned 529 assets/distributions.",
            ["FAFSA", "grandparent", "529", "50%", "CSS Profile"],
            f"{greet} I own a ${plan_529:,.2f} 529 plan for my grandchild who is applying to college. I heard that paying tuition from a grandparent-owned 529 hurts their financial aid by 50% as untaxed student income—is that still true?",
            f"Under the federal **FAFSA Simplification Act** (effective starting with the 2024–25 award year), the historic **50%** student-income penalty on **grandparent**-owned **529** distributions was eliminated on the federal **FAFSA**. Neither the ${plan_529:,.2f} grandparent-owned 529 asset balance nor qualified distributions paid for the student are reported as student untaxed income on the simplified FAFSA—whereas a parent-owned 529 is still assessed as a parental asset (at up to 5.64%). However, there is one major institutional caveat: roughly 200+ selective private colleges and universities require the **CSS Profile** (in addition to FAFSA) to award their own institutional grant aid, and the CSS Profile explicitly asks about 529 plans held by anyone (including grandparents) naming the student as beneficiary. Families evaluating both federal and private institutional aid typically verify each target university's CSS Profile policy before structuring ownership or distribution timing. Would you like any account changes today?",
            "Can a grandparent-owned 529 also roll unused money into the grandchild's Roth IRA under SECURE 2.0?",
            "Yes—provided the 529 account has been maintained for at least 15 years, contributions/earnings from the last 5 years are excluded, annual transfers stay within the beneficiary's annual Roth IRA limit (requiring earned income), and lifetime rollovers do not exceed $35,000 per beneficiary under IRC §529(c)(3)(E).",
            render_decline(rng, persona),
            f"Understood—no account changes made. You have the FAFSA Simplification grandparent-529 treatment vs. CSS Profile institutional-aid caveat for your ${plan_529:,.2f} plan.",
            "Explained FAFSA Simplification removal of grandparent 529 50% penalty vs. CSS Profile institutional aid rules.",
            kb_doc="KB-042",
        )

    if scenario_id == "law26_wash_sale_crypto_vs_spot_etf":
        loss_amt = rng.choice([28_000, 55_000, 95_000])
        return reg(
            "IRC §1091 / Notice 2014-21",
            "Direct Spot Crypto (Property) vs. Spot Bitcoin ETF (Security) Wash-Sale Asymmetry",
            {"unrealized_loss": loss_amt},
            "Client holds a Spot Bitcoin ETF at a loss and wants to sell it and buy it back 5 minutes later claiming 'crypto has no wash-sale rule'.",
            "Distinguish direct spot cryptocurrency (treated as property under IRS Notice 2014-21, historically outside literal IRC §1091 'stock or securities' wording, though subject to IRC §7701(o) economic-substance doctrine and pending legislative proposals) from Spot Bitcoin/Ethereum ETFs (which ARE registered securities fully subject to the 30-day IRC §1091 wash-sale rule!).",
            ["1091", "Notice 2014-21", "property", "ETF", "security", "7701(o)", f"{loss_amt:,.2f}"],
            f"{greet} My Spot Bitcoin ETF has a ${loss_amt:,.2f} unrealized loss. Since crypto isn't covered by wash-sale rules, I can sell my Spot Bitcoin ETF today and buy the exact same ETF back 5 minutes later to harvest the ${loss_amt:,.2f} loss, right?",
            f"No—there is a critical legal distinction between direct spot cryptocurrency and a **Spot Bitcoin ETF**. Under **IRS Notice 2014-21**, direct spot digital assets (like BTC held in a wallet/exchange) are classified as **property** rather than 'stock or securities,' which is why literal **IRC §1091** wash-sale rules have historically not applied to direct spot crypto (though immediate round-trip trades still face potential IRS scrutiny under the **IRC §7701(o)** economic-substance doctrine and recurring Congressional proposals to extend §1091 to digital assets). By contrast, a **Spot Bitcoin ETF** traded on a brokerage exchange IS legally a **security** (shares of a grantor trust/ETP)—meaning selling it for a ${loss_amt:,.2f} loss and repurchasing the same (or substantially identical) ETF within 30 days before or after the sale **triggers a full IRC §1091 wash-sale disallowance**, deferring the loss into the replacement shares' basis. Would you like any order placed today?",
            "What if I sell my Spot Bitcoin ETF at a loss and buy direct spot Bitcoin on a crypto exchange instead?",
            "Practitioners note that whether direct spot Bitcoin and a Spot Bitcoin grantor-trust ETF could be challenged as 'substantially identical' or lacking economic substance under IRC §7701(o) has not been definitively litigated by the IRS, so tax counsel evaluates both statutory risk and execution/custody fee trade-offs.",
            render_decline(rng, persona),
            f"Understood—no order placed. Your accounts remain unchanged, and you have the exact IRC §1091 security rule for Spot Bitcoin ETFs vs. IRS Notice 2014-21 property treatment for direct crypto on your ${loss_amt:,.2f} loss.",
            "Distinguished Spot Bitcoin ETF (security fully subject to IRC §1091) from direct spot crypto (Notice 2014-21 property + §7701(o) risk).",
            kb_doc="KB-042",
        )

    return False
