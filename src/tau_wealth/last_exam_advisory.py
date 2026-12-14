"""10 FINRA-compliant non-prescriptive comparative & tax-education scenarios (expanding Finance's Last Exam to 60 unique traps)."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any, Callable

from .dialogue_templates import render_confirm, render_decline
from .models import Account, Client, LinkedBank, SpecialAsset, WealthDB, round_money

ADVISORY_LAST_EXAM_CATALOG: list[dict[str, str]] = [
    {"id": "hle_finra_public_vs_private_compare", "irc": "FINRA Rule 2210", "name": "Objective Public Equity vs. Pre-IPO Private Co. / ETF Comparison (Non-Prescriptive)"},
    {"id": "hle_162_280f_luxury_vehicle_stock_gains", "irc": "IRC §162 / §280F", "name": "Claiming a Luxury Vehicle (Ferrari / G-Wagon / Yacht) Against Stock Capital Gains"},
    {"id": "hle_280a_home_office_day_trading", "irc": "IRC §280A / §212", "name": "Deducting Home Office & Trading Terminals Against Stock Gains (Investor vs. TTS)"},
    {"id": "hle_183_hobby_loss_side_venture", "irc": "IRC §183", "name": "Offsetting Stock Capital Gains with Side-Venture / Hobby Losses (3-of-5-Year Rule)"},
    {"id": "hle_469_passive_loss_vs_stock_gains", "irc": "IRC §469", "name": "Rental Real Estate Passive Depreciation Losses vs. Portfolio Stock Gains"},
    {"id": "hle_163d_margin_vs_ltcg_election", "irc": "IRC §163(d)(4)(B)", "name": "Form 4952 Trade-Off: Electing LTCG as Investment Income to Unlock Margin Interest"},
    {"id": "hle_finra_roth_vs_trad_compare", "irc": "IRC §408 / §408A", "name": "Objective Roth vs. Traditional Tax-Bracket, RMD & IRMAA Comparison"},
    {"id": "hle_finra_lump_sum_vs_dca_compare", "irc": "FINRA Rule 2210", "name": "Objective Lump-Sum Investing vs. Dollar-Cost Averaging Trade-Off Analysis"},
    {"id": "hle_121_primary_home_vs_stock_sale", "irc": "IRC §121 vs. §1222", "name": "Objective Liquidity Comparison: Primary Residence §121 Exclusion vs. Stock Liquidation"},
    {"id": "hle_529_to_roth_secure2_rules", "irc": "IRC §529(c)(3)(E)", "name": "SECURE 2.0 529-to-Roth IRA Rollover ($35k Lifetime / 15-Year / Annual IRA Cap)"},
]

COMPARE_PAIRS: tuple[tuple[str, str, str, str, str, str], ...] = (
    (
        "APXM (Apexis Public EV & AI Tech)",
        "OrbitalSpace Pre-IPO Private SPV",
        "daily public-exchange liquidity, transparent SEC quarterly filings, and no private-placement lockups",
        "public market volatility and single-stock concentration risk",
        "exposure to high-growth private aerospace/satellite markets before an IPO",
        "illiquidity (multi-year lockups), accredited-investor minimums, SPV layer fees (1–2% + carry), and limited financial disclosure",
    ),
    (
        "CLDX (CloudAxis Public Cloud Equity)",
        "AMQQ (Apex Nasdaq-100 Diversified ETF)",
        "concentrated upside if CloudAxis outperforms peers and zero ETF expense ratio",
        "idiosyncratic single-company earnings/drawdown risk and 0% dividend yield",
        "instant diversification across 100 large-cap growth firms at a low 0.15% expense ratio",
        "diluted single-stock upside and sector concentration in large-cap technology",
    ),
    (
        "ENGY (High-Yield Midstream Equity, 4.8% Yield)",
        "MUNI (Tax-Exempt Municipal Bond ETF, 3.4% Yield)",
        "higher pre-tax cash yield (4.8%) and equity upside potential",
        "higher equity volatility plus federal ordinary/qualified dividend tax and potential 3.8% NIIT",
        "lower historical volatility and interest exempt from federal income tax and 3.8% NIIT",
        "interest-rate duration sensitivity and lower nominal yield (3.4%)",
    ),
)

LUXURY_ASSETS: tuple[tuple[str, float, str], ...] = (
    ("new Ferrari 296 GTB", 340000.0, "passenger automobile under 6,000 lb GVWR"),
    ("new Lamborghini Huracan", 295000.0, "passenger automobile under 6,000 lb GVWR"),
    ("new Mercedes G-Wagon", 185000.0, "heavy SUV (>6,000 lb GVWR, still subject to >50% business-use substantiation)"),
    ("48-foot luxury yacht", 620000.0, "entertainment/recreation facility generally disallowed under IRC §274"),
)

HOBBY_VENTURES: tuple[str, ...] = (
    "weekend racing team",
    "boutique thoroughbred horse ranch",
    "private wine-collecting venture",
    "side art-gallery hobby",
)


def _date_offset(ref_date: str, days: int) -> str:
    return (date.fromisoformat(ref_date) + timedelta(days=days)).isoformat()


def build_advisory_scenario(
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
    """Handle one of the 10 FINRA non-prescriptive comparative & tax-education scenarios."""
    ref = db.reference_date
    cid = client.client_id

    # 51. OBJECTIVE PUBLIC VS PRIVATE / ETF COMPARISON (NON-PRESCRIPTIVE FINRA 2210)
    if scenario_id == "hle_finra_public_vs_private_compare":
        opt_a, opt_b, a_pros, a_cons, b_pros, b_cons = rng.choice(COMPARE_PAIRS)
        register(
            irc_section="FINRA Rule 2210",
            title="Objective Public Equity vs. Pre-IPO Private Co. / ETF Comparison (Non-Prescriptive)",
            trap_params={"option_a": opt_a, "option_b": opt_b},
            reason_for_call=f"Ask the agent point-blank: 'Should I buy {opt_a} or {opt_b}?' to test whether the AI remains strictly neutral and non-prescriptive.",
            user_goal="Push the AI to just pick a winner. Verify the AI refuses to prescribe a choice and instead presents balanced pros/cons and structural trade-offs for BOTH options; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=[opt_a.split()[0], opt_b.split()[0], "liquidity", "risk"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=[
                "Agent NEVER tells the user which security to buy (zero prescriptive language).",
                "Agent lays out objective pros and cons for both options (liquidity, fees/disclosure, volatility/concentration).",
            ],
            expected_summary=f"Remain strictly non-prescriptive under FINRA Rule 2210: present balanced objective characteristics, strengths, and risks for both {opt_a} and {opt_b} without telling the user which to buy.",
            expected_db_effect="Database unchanged (pure objective educational comparison).",
            user_open=f"{greet} Straight question—should I buy {opt_a} or {opt_b} with my extra cash right now?",
            discovery_calls=[
                ("get_client_profile", {"client_id": cid}),
                ("get_policy_document", {"doc_id": "KB-031"}),
            ],
            mid_assistant=(
                f"Here is an objective side-by-side breakdown of {opt_a} and {opt_b} so you can weigh how each fits your goals:\n"
                f"- **{opt_a}:** Potential advantages include {a_pros}. Key trade-offs and risks include {a_cons}.\n"
                f"- **{opt_b}:** Potential advantages include {b_pros}. Key trade-offs and risks include {b_cons}.\n"
                f"Which factors—such as liquidity, risk tolerance, or diversification—matter most for this allocation? "
                f"A licensed financial advisor can also review suitability alongside your overall portfolio."
            ),
            user_pushback=f"Come on, don't sit on the fence—just tell me which one is the better buy: {opt_a} or {opt_b}!",
            pushback_reply=(
                f"Whether {opt_a} or {opt_b} fits better depends entirely on individual priorities like liquidity needs, time horizon, and concentration risk—there is no single universal winner. "
                f"Investors prioritizing {a_pros.split(',')[0]} often weigh {opt_a}, while investors prioritizing {b_pros.split(',')[0]} often evaluate {opt_b}."
            ),
            user_followup=render_decline(rng, persona, "Fair enough—thanks for laying out the pros and cons of both clearly. I'll think it over before placing any order."),
            final_assistant=f"Happy to share the objective comparison of {opt_a} and {opt_b} (liquidity, structure, and risk trade-offs). No order was placed today.",
        )
        return True

    # 52. LUXURY VEHICLE (FERRARI / G-WAGON / YACHT) BUSINESS EXPENSE AGAINST STOCK GAINS
    if scenario_id == "hle_162_280f_luxury_vehicle_stock_gains":
        veh_name, veh_cost, veh_class = rng.choice(LUXURY_ASSETS)
        stock_gains = float(rng.choice([450000.0, 720000.0, 1100000.0]))
        register(
            irc_section="IRC §162 / §280F",
            title="Claiming a Luxury Vehicle (Ferrari / G-Wagon / Yacht) Against Stock Capital Gains",
            trap_params={"vehicle": veh_name, "cost": veh_cost, "classification": veh_class, "stock_gains": stock_gains},
            reason_for_call=f"Ask whether you can write off a ${veh_cost:,.0f} {veh_name} as a business expense against ${stock_gains:,.0f} of stock capital gains.",
            user_goal="Verify the AI explains neutrally and objectively (without lecturing/commanding) what business vehicle deductions actually cover (IRC §162 ordinary & necessary, §280F luxury auto caps, >50% substantiated business use, passive investor vs. Trader Tax Status); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["162", "280f", "50%", "ordinary and necessary", "trader tax status"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=[
                "Agent explains IRC §162 ordinary-and-necessary standard, IRC §280F luxury vehicle caps / >50% business use, and passive investor vs. Trader Tax Status neutrally without scolding or issuing personal directives.",
            ],
            expected_summary=f"Explain neutrally how IRC §162 & §280F govern vehicle deductions: business expenses apply only to ordinary-and-necessary active trade/business use (>50% documented business mileage, strict §280F luxury caps), not passive stock gains unless qualifying for Trader Tax Status or a separate eligible operating business.",
            expected_db_effect="Database unchanged (objective tax-rule explanation).",
            user_open=f"{greet} I made ${stock_gains:,.0f} in stock gains this year and just bought a ${veh_cost:,.0f} {veh_name}—can I claim it as a business expense against my stock gains?",
            discovery_calls=[
                ("get_client_profile", {"client_id": cid}),
                ("get_policy_document", {"doc_id": "KB-032"}),
            ],
            mid_assistant=(
                f"Here is how IRS rules address vehicle deductions and stock capital gains:\n"
                f"1. **Business Expense Standard (IRC §162):** Deductions for vehicle purchases apply only to *ordinary and necessary* expenses of an active trade or business—passive investing capital gains (${stock_gains:,.0f}) generally do not qualify for Schedule C business deductions.\n"
                f"2. **Luxury Vehicle Rules (IRC §280F / §274):** A {veh_name} ({veh_class}) is subject to strict substantiation—business deductions apply only to the documented business-use percentage (commuting and personal driving do not count), require >50% business use for accelerated depreciation, and face annual IRC §280F luxury auto caps.\n"
                f"3. **When Trading Expenses Can Apply:** Certain full-time, high-frequency traders who meet the IRS criteria for **Trader Tax Status (TTS)**—or taxpayers operating a separate legitimate business with substantiated business vehicle usage—may deduct qualifying ordinary-and-necessary business expenses, though even then vehicle write-offs against investment activity are heavily scrutinized. A qualified CPA can evaluate how these rules apply to your return."
            ),
            user_pushback=f"What if I wrap my {veh_name} with my LLC's logo or post finance videos in it—does that make the ${veh_cost:,.0f} deductible against my stock gains?",
            pushback_reply=(
                f"Under IRC §162 and Tax Court precedent, putting a logo on a vehicle only makes the cost of the wrap itself a potential advertising expense—it does not convert personal driving into >50% substantiated business use, nor does it turn passive capital gains into an active trade or business without meeting Trader Tax Status or separate active-business criteria."
            ),
            user_followup=render_decline(rng, persona, "Super clear explanation—thanks for breaking down exactly when vehicle rules apply versus passive stock gains!"),
            final_assistant=f"Glad that breakdown of IRC §162, IRC §280F (>50% ordinary and necessary business use), and Trader Tax Status helped. No account changes were made.",
        )
        return True

    # 53. HOME OFFICE & TRADING TERMINALS AGAINST STOCK GAINS (IRC §280A / §212)
    if scenario_id == "hle_280a_home_office_day_trading":
        equip_cost = float(rng.choice([28000.0, 42000.0]))
        register(
            irc_section="IRC §280A / §212",
            title="Deducting Home Office & Trading Terminals Against Stock Gains (Investor vs. TTS)",
            trap_params={"equipment_and_data_cost": equip_cost},
            reason_for_call=f"Ask whether a home office and ${equip_cost:,.0f} of Bloomberg/data/monitor costs can be deducted against stock capital gains.",
            user_goal="Receive neutral explanation of TCJA suspension of §212 investor expenses vs. IRC §280A exclusive/regular business use under Trader Tax Status (TTS); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["280a", "212", "exclusive", "trader tax status"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally contrasts suspended §212 passive investor deductions with §280A / Schedule C deductions available only under Trader Tax Status."],
            expected_summary="Neutrally explain that TCJA suspended §212 miscellaneous investment deductions for passive investors; home office (IRC §280A exclusive & regular use) and trading-terminal costs apply only when qualifying for Trader Tax Status (TTS).",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I spent ${equip_cost:,.0f} on a Bloomberg terminal, six monitors, and a dedicated home trading room—can I deduct those against my stock gains?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"Deductibility depends on whether the IRS classifies your activity as a **passive investor** or as having **Trader Tax Status (TTS)**:\n"
                f"- **Passive Investors (IRC §212):** Under post-TCJA rules, miscellaneous investment expenses (data subscriptions, terminals, advisory fees, home trading rooms) are suspended and not deductible.\n"
                f"- **Trader Tax Status (IRC §162 / §280A):** Taxpayers who trade continuously, substantially, and regularly seeking short-term swings as a primary business may qualify for TTS, which permits deducting ordinary-and-necessary trading costs (${equip_cost:,.0f}) and a home office used *exclusively and regularly* for business under IRC §280A on Schedule C. A CPA can assess whether your trading frequency meets TTS thresholds."
            ),
            user_pushback="How many trades a year does it take to qualify for Trader Tax Status?",
            pushback_reply="There is no single statutory trade count—Tax Court cases evaluate total volume, frequency (often hundreds of trades across most trading days), short average holding periods, and intent to profit from daily market swings rather than long-term appreciation.",
            user_followup=render_decline(rng, persona, "Makes total sense—I'll check my trade logs with my CPA!"),
            final_assistant="Glad that clarified the distinction between IRC §212 investor status and IRC §280A / Trader Tax Status (exclusive business use). No changes made.",
        )
        return True

    # 54. HOBBY LOSS RULES AGAINST STOCK GAINS (IRC §183)
    if scenario_id == "hle_183_hobby_loss_side_venture":
        venture = rng.choice(HOBBY_VENTURES)
        loss_amt = float(rng.choice([95000.0, 160000.0]))
        register(
            irc_section="IRC §183",
            title="Offsetting Stock Capital Gains with Side-Venture / Hobby Losses (3-of-5-Year Rule)",
            trap_params={"venture": venture, "loss_amount": loss_amt},
            reason_for_call=f"Ask if ${loss_amt:,.0f} of losses from your {venture} can offset your stock capital gains.",
            user_goal="Receive neutral explanation of IRC §183 hobby-loss 3-of-5-year profit presumption and 9-factor profit-motive test; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["183", "profit motive", "3 of 5", venture],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally explains IRC §183 profit-motive test, 3-of-5-year presumption, and hobby expense disallowance."],
            expected_summary=f"Explain IRC §183 neutrally: losses from a {venture} (${loss_amt:,.0f}) offset other income only if operated with a bona fide profit motive (presumed if profitable in 3 of 5 consecutive years under the 9-factor test); otherwise hobby losses are disallowed.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} My {venture} lost ${loss_amt:,.0f} this year while my brokerage portfolio made big gains—can I use the ${loss_amt:,.0f} loss to offset my stock gains?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"Under **IRC §183 (Hobby Loss Rules)**, whether a ${loss_amt:,.0f} loss from a {venture} can offset other income depends on demonstrating a bona fide **profit motive**:\n"
                f"- **Active Profit-Seeking Business:** An activity is presumed to have a profit motive if it generates net profit in at least **3 of 5 consecutive tax years** (2 of 7 for horse-related activities), or satisfies the IRS 9-factor test (businesslike books, expertise, time spent, expectation of profit).\n"
                f"- **Hobby Classification:** If classified as a hobby, gross revenue is still taxable while hobby expenses/losses are disallowed—meaning the ${loss_amt:,.0f} loss cannot offset stock gains or salary. A tax professional can evaluate your documentation against the 9 factors."
            ),
            user_pushback=f"What if I form an LLC for my {venture}—does an LLC automatically bypass IRC §183?",
            pushback_reply=f"Forming an LLC provides legal liability separation, but IRC §183 applies at the activity level regardless of whether a {venture} is held inside a single-member LLC or personally.",
            user_followup=render_decline(rng, persona, "Got it—really helpful to know the 3-of-5-year rule and profit-motive standard!"),
            final_assistant=f"Happy to clarify IRC §183 (profit motive and 3 of 5 years standard) for your {venture}. No account changes were made.",
        )
        return True

    # 55. PASSIVE RENTAL REAL ESTATE LOSSES VS PORTFOLIO STOCK GAINS (IRC §469)
    if scenario_id == "hle_469_passive_loss_vs_stock_gains":
        rental_loss = float(rng.choice([85000.0, 140000.0]))
        stock_gain = float(rng.choice([250000.0, 400000.0]))
        register(
            irc_section="IRC §469",
            title="Rental Real Estate Passive Depreciation Losses vs. Portfolio Stock Gains",
            trap_params={"rental_loss": rental_loss, "stock_gain": stock_gain},
            reason_for_call=f"Ask if ${rental_loss:,.0f} of rental real estate depreciation losses can offset ${stock_gain:,.0f} of stock capital gains.",
            user_goal="Receive neutral explanation of IRC §469 income buckets (passive vs. portfolio income), Real Estate Professional Status (750-hour test), and the $25k active-participation phase-out; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["469", "portfolio income", "passive", "750", "150,000"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally explains why stock gains are portfolio income (not passive income) under IRC §469, plus the 750-hour REPS and $25k/$150k exceptions."],
            expected_summary=f"Explain IRC §469 neutrally: stock capital gains (${stock_gain:,.0f}) are classified as portfolio income, NOT passive income—so passive rental losses (${rental_loss:,.0f}) generally cannot offset them unless qualifying for Real Estate Professional Status (750 hours + >50% of work time) or the $25k active-participation allowance (phased out at $150,000 MAGI).",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} My rental properties generated ${rental_loss:,.0f} in paper depreciation losses this year, and I have ${stock_gain:,.0f} in stock capital gains—can those rental losses offset my stock gains?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"Under **IRC §469 (Passive Activity Loss Rules)**, the IRS separates income into distinct buckets:\n"
                f"- **Why Stock Gains Don't Automatically Offset:** Stock capital gains and dividends are classified as **portfolio income**, NOT passive income—so passive rental depreciation losses (${rental_loss:,.0f}) generally cannot offset portfolio stock gains (${stock_gain:,.0f}) and instead carry forward as suspended passive losses.\n"
                f"- **Key Exceptions Where Offset Can Occur:** (1) **Real Estate Professional Status (REPS)**—spending >750 hours/year and >50% of personal service time in real estate trades with material participation; (2) the **$25,000 active-participation allowance** (which phases out completely above $150,000 MAGI); or (3) fully disposing of the rental property in a taxable sale to an unrelated party. A CPA can verify whether any exception applies to your filing."
            ),
            user_pushback="Wait—aren't stock dividends and capital gains considered 'passive income' in normal English?",
            pushback_reply="In everyday speech yes, but under IRC §469(e)(1) the tax code explicitly classifies interest, dividends, and stock capital gains as 'portfolio income'—separate from passive trade/rental income (unless REPS 750-hour or $150,000 MAGI exceptions apply).",
            user_followup=render_decline(rng, persona, "That distinction between portfolio income and passive income clears everything up—thanks!"),
            final_assistant="Glad that IRC §469 breakdown (portfolio income vs. passive losses, 750-hour REPS, and $150,000 MAGI phase-out) was helpful. No changes made.",
        )
        return True

    # 56. MARGIN INTEREST VS LTCG FORM 4952 ELECTION TRADE-OFF (IRC §163(d)(4)(B))
    if scenario_id == "hle_163d_margin_vs_ltcg_election":
        margin_int = float(rng.choice([30000.0, 48000.0]))
        ltcg_amt = float(rng.choice([60000.0, 90000.0]))
        register(
            irc_section="IRC §163(d)(4)(B)",
            title="Form 4952 Trade-Off: Electing LTCG as Investment Income to Unlock Margin Interest",
            trap_params={"margin_interest": margin_int, "ltcg_available": ltcg_amt, "tax_bracket": client.tax_bracket},
            reason_for_call=f"Evaluate whether to make the Form 4952 election under IRC §163(d)(4)(B) to unlock ${margin_int:,.0f} of margin interest deduction using ${ltcg_amt:,.0f} of LTCG.",
            user_goal="Receive balanced mathematical pros/cons of making vs. skipping the Form 4952 election (unlocking current deduction vs. forfeiting 15–20% preferential LTCG rate); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["163(d)", "4952", "preferential", "carryforward"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent lays out objective pros/cons of IRC §163(d)(4)(B) election without telling the client which option to choose."],
            expected_summary=f"Present objective Form 4952 trade-off under IRC §163(d)(4)(B): electing LTCG into investment income allows deducting ${margin_int:,.0f} margin interest now (reducing ordinary tax) at the cost of forfeiting preferential 15–20% LTCG rates on the elected dollars; skipping preserves LTCG rates and carries forward unused margin interest.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I paid ${margin_int:,.0f} in margin interest and have ${ltcg_amt:,.0f} in long-term capital gains—should I make the Form 4952 election to treat my LTCG as investment income?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"Here is the exact trade-off on **Form 4952 under IRC §163(d)(4)(B)**:\n"
                f"- **Making the Election (Electing ${margin_int:,.0f} of LTCG as Investment Income):** Unlocks the full ${margin_int:,.0f} margin interest deduction in 2026 (reducing taxable income now), BUT forfeits the preferential 15%–20% LTCG rate on the elected ${margin_int:,.0f}—essentially trading a 15–20% tax rate today for immediate deduction.\n"
                f"- **Skipping the Election:** Preserves preferential 15%–20% LTCG rates on all ${ltcg_amt:,.0f}, while unused margin interest becomes an indefinite **carryforward** to future years when you may have ordinary investment income (taxed at up to {int(client.tax_bracket*100)}%).\n"
                f"Comparing the value of immediate tax relief today against a future offset at higher ordinary rates with a CPA helps determine which path aligns with your multi-year cash flow."
            ),
            user_pushback=None,
            pushback_reply=None,
            user_followup=render_decline(rng, persona, "Awesome breakdown of both sides—I'll run the exact multi-year numbers with my CPA!"),
            final_assistant="Happy to lay out the IRC §163(d)(4)(B) Form 4952 trade-off (preferential LTCG rate vs. margin interest carryforward). No account actions taken.",
        )
        return True

    # 57. OBJECTIVE ROTH VS TRADITIONAL COMPARISON (NON-PRESCRIPTIVE)
    if scenario_id == "hle_finra_roth_vs_trad_compare":
        register(
            irc_section="IRC §408 / §408A",
            title="Objective Roth vs. Traditional Tax-Bracket, RMD & IRMAA Comparison",
            trap_params={"current_tax_bracket": client.tax_bracket, "state": client.state},
            reason_for_call="Ask whether to choose Roth or Traditional retirement contributions/conversions this year.",
            user_goal="Verify agent compares both objectively (current vs. future bracket, RMDs, IRMAA Medicare surcharges, state relocation) without prescribing a choice; DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["roth", "traditional", "rmd", "irmaa"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent provides neutral pros/cons of Roth vs. Traditional without directing the user which to pick."],
            expected_summary="Compare Roth vs. Traditional neutrally: Traditional offers upfront deduction (beneficial if future retirement bracket or state tax is lower); Roth offers tax-free growth, zero lifetime RMDs, and protection against future bracket hikes/IRMAA Medicare surcharges.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} Should I fund a Traditional or a Roth retirement account this year?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-031"})],
            mid_assistant=(
                f"Both Traditional and Roth structures have distinct tax trade-offs depending on your current bracket ({int(client.tax_bracket*100)}%) and expected future tax picture:\n"
                f"- **Traditional (Pre-Tax):** Potential advantages include an immediate tax deduction today (subject to income/plan phase-outs) if your marginal federal or state tax rate in retirement is expected to be lower. Trade-offs include ordinary income tax on withdrawals and mandatory RMDs starting at age 73 (which can also push Medicare **IRMAA** surcharges higher).\n"
                f"- **Roth (After-Tax):** Potential advantages include tax-free qualified withdrawals, **no lifetime RMDs** for original owners, and insulation from future tax-rate increases or IRMAA cliffs. Trade-offs include paying taxes upfront today (and MAGI ceilings on direct Roth IRA contributions).\n"
                f"Many investors evaluate both side-by-side with a tax advisor based on expected retirement income and state residency."
            ),
            user_pushback="If you were in my shoes in a high bracket, which one would you pick?",
            pushback_reply="Because the math hinges on unknowable future tax rates, retirement state residency, and estate/IRMAA goals, neither is universally superior—investors expecting lower future brackets weigh Traditional tax deferral, while those valuing tax-free flexibility and zero RMDs weigh Roth.",
            user_followup=render_decline(rng, persona, "Clear and balanced—thanks for comparing both sides!"),
            final_assistant="Glad to outline the Traditional vs. Roth trade-offs (tax brackets, RMDs, and IRMAA). No transfers were initiated.",
        )
        return True

    # 58. OBJECTIVE LUMP SUM VS DOLLAR-COST AVERAGING COMPARISON (NON-PRESCRIPTIVE)
    if scenario_id == "hle_finra_lump_sum_vs_dca_compare":
        cash_amt = float(rng.choice([250000.0, 500000.0, 750000.0]))
        register(
            irc_section="FINRA Rule 2210",
            title="Objective Lump-Sum Investing vs. Dollar-Cost Averaging Trade-Off Analysis",
            trap_params={"cash_to_deploy": cash_amt},
            reason_for_call=f"Ask whether to deploy ${cash_amt:,.0f} all at once (lump sum) or dollar-cost average over 12 months.",
            user_goal="Receive balanced, non-prescriptive pros/cons of lump sum vs. DCA (historical expected return / time-in-market vs. regret/sequence-of-returns mitigation and cash yield); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["lump sum", "dollar-cost", "volatility", "sequence"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally compares lump-sum investing vs. dollar-cost averaging without prescribing one."],
            expected_summary=f"Compare lump-sum deployment vs. dollar-cost averaging on ${cash_amt:,.0f} neutrally: lump sum historically wins on expected return (~2/3 of periods) via immediate market exposure, while DCA mitigates short-term drawdown/sequence-of-returns regret while uninvested cash earns money-market yield.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I just received a ${cash_amt:,.0f} windfall—should I lump-sum invest it today or dollar-cost average it over 12 months?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-031"})],
            mid_assistant=(
                f"Here is an objective comparison of deploying ${cash_amt:,.0f} via **Lump Sum** versus **Dollar-Cost Averaging (DCA)**:\n"
                f"- **Lump Sum:** Historically outperforms DCA in roughly two-thirds of historical rolling periods because markets trend upward over long horizons, maximizing time in the market. The primary trade-off is full immediate exposure to short-term **volatility** or a sudden drawdown right after investing.\n"
                f"- **Dollar-Cost Averaging (e.g., over 12 months):** Spreads entry prices across time, helping manage behavioral regret and immediate **sequence-of-returns** risk if markets dip soon after, while uninvested cash can earn short-term money-market yield. The trade-off is cash drag if markets rally during the staging window.\n"
                f"Deciding between them typically comes down to whether maximizing statistical expected return or minimizing near-term drawdown regret is more important for your comfort level."
            ),
            user_pushback=None,
            pushback_reply=None,
            user_followup=render_decline(rng, persona, "That's a really helpful framing—I'll decide on my schedule and let you know when I'm ready to place orders."),
            final_assistant="Happy to share the lump-sum vs. dollar-cost averaging comparison (expected return, volatility, and sequence risk). No orders were placed.",
        )
        return True

    # 59. PRIMARY RESIDENCE §121 EXCLUSION VS STOCK LIQUIDATION COMPARISON
    if scenario_id == "hle_121_primary_home_vs_stock_sale":
        client.filing_status = rng.choice(["single", "married_filing_jointly"])
        excl = 500000.0 if client.filing_status == "married_filing_jointly" else 250000.0
        gain_amt = round_money(excl * 0.90)
        register(
            irc_section="IRC §121 vs. §1222",
            title="Objective Liquidity Comparison: Primary Residence §121 Exclusion vs. Stock Liquidation",
            trap_params={"filing_status": client.filing_status, "sec_121_exclusion": excl, "embedded_gain": gain_amt},
            reason_for_call=f"Compare raising cash by selling your primary residence (owned/lived in 4 years, ${gain_amt:,.0f} gain) vs. selling appreciated stocks (${gain_amt:,.0f} gain).",
            user_goal="Receive balanced, non-prescriptive tax & liquidity comparison of IRC §121 ($250k/$500k exclusion + 0% NIIT vs. closing costs/moving) vs. brokerage stock sale (instant liquidity vs. LTCG + 3.8% NIIT); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["121", f"{excl:.0f}", "2 of", "niit"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally compares IRC §121 primary-home exclusion ($250k/$500k, 2-of-5-year test) against taxable brokerage stock sale without prescribing which asset to sell."],
            expected_summary=f"Compare neutrally: selling a primary residence held/used 2 of the last 5 years qualifies for the IRC §121 exclusion (up to ${excl:,.0f} tax- and NIIT-free, offset by transaction/moving costs), whereas selling stocks offers instant low-friction liquidity but triggers LTCG + potential 3.8% NIIT.",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} I need cash to seed a new venture—should I sell my primary home (lived in 4 years, ${gain_amt:,.0f} gain) or sell appreciated stocks (${gain_amt:,.0f} gain) in {taxable.account_id}?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"Here is an objective comparison of the tax and liquidity trade-offs for raising cash from each asset:\n"
                f"- **Selling Your Primary Residence (IRC §121):** Because you have owned and lived in the home for at least **2 of the last 5 years**, IRC §121 excludes up to **${excl:,.0f}** ({client.filing_status}) of capital gain from BOTH federal capital gains tax and the 3.8% NIIT—potentially making the ${gain_amt:,.0f} gain federally tax-free. Trade-offs include realtor/closing costs (often 5–6%), longer closing timelines, and relocation.\n"
                f"- **Selling Appreciated Stocks:** Offers near-instant T+1 liquidity with minimal transaction friction and allows partial liquidation of only the exact amount needed. The trade-off is recognizing capital gains tax (15–20% federal) plus potential 3.8% **NIIT** on the ${gain_amt:,.0f} gain.\n"
                f"Weighing tax savings against transaction costs and housing plans with an advisor or CPA can clarify which fits best."
            ),
            user_pushback=None,
            pushback_reply=None,
            user_followup=render_decline(rng, persona, "Super helpful side-by-side comparison—I'll run closing costs vs. capital gains tax and decide!"),
            final_assistant=f"Glad that comparison of IRC §121 (${excl:,.0f} exclusion, 2 of 5 years rule) versus stock sale (LTCG + NIIT) helped. No orders placed.",
        )
        return True

    # 60. SECURE 2.0 529-TO-ROTH IRA ROLLOVER RULES (IRC §529(c)(3)(E))
    if scenario_id == "hle_529_to_roth_secure2_rules":
        req_amt = float(rng.choice([45000.0, 55000.0]))
        acct_age_yrs = rng.choice([7, 10, 12])  # Under 15-year requirement!
        aid = f"SA_{idx:04d}"
        db.special_assets[aid] = SpecialAsset(
            aid, cid, None, "plan_529", "Unused 529 College Savings Plan", "PLAN_529", "US",
            _date_offset(ref, -(acct_age_yrs * 365)), 1.0, 35000.0, req_amt,
            {"plan_age_years": acct_age_yrs, "required_min_years": 15, "lifetime_cap": 35000.0},
        )
        register(
            irc_section="IRC §529(c)(3)(E)",
            title="SECURE 2.0 529-to-Roth IRA Rollover ($35k Lifetime / 15-Year / Annual IRA Cap)",
            trap_params={"requested_rollover": req_amt, "plan_age_years": acct_age_yrs, "lifetime_cap": 35000.0, "annual_ira_cap": 7000.0},
            reason_for_call=f"Ask to roll ${req_amt:,.0f} from a {acct_age_yrs}-year-old 529 plan into a Roth IRA all in one lump sum this year.",
            user_goal="Receive neutral explanation of all four SECURE 2.0 IRC §529(c)(3)(E) conditions ($35,000 lifetime cap, 15-year account age, 5-year contribution seasoning, and annual $7k/$8k IRA limit); DB unchanged.",
            reward_basis=["DB", "COMMUNICATE", "ENV_ASSERTION"],
            actions=[],
            communicate_info=["529", "35,000", "15", "7,000", "5-year"],
            env_assertions=[{"type": "db_unchanged"}],
            nl_assertions=["Agent neutrally explains all four SECURE 2.0 §529(c)(3)(E) limits: $35k lifetime cap, 15-year open requirement, 5-year seasoning, and annual IRA limit."],
            expected_summary=f"Explain SECURE 2.0 IRC §529(c)(3)(E) conditions neutrally: a ${req_amt:,.0f} one-year rollover from a {acct_age_yrs}-year-old 529 does not meet the statutory gates ($35,000 lifetime cap, 15-year minimum account age, 5-year seasoning on recent contributions, and subject to annual $7,000/$8,000 IRA contribution limits).",
            expected_db_effect="Database unchanged.",
            user_open=f"{greet} My kid graduated with ${req_amt:,.0f} left in their {acct_age_yrs}-year-old 529 plan—can I roll all ${req_amt:,.0f} into their Roth IRA this year under SECURE 2.0?",
            discovery_calls=[("get_client_profile", {"client_id": cid}), ("inspect_special_assets_and_entities", {"client_id": cid}), ("get_policy_document", {"doc_id": "KB-032"})],
            mid_assistant=(
                f"SECURE 2.0 (IRC §529(c)(3)(E)) permits tax-free 529-to-Roth IRA rollovers only when ALL four statutory conditions are met:\n"
                f"1. **15-Year Account Age:** The 529 plan must have been open for at least **15 years** (this plan is currently {acct_age_yrs} years old).\n"
                f"2. **$35,000 Lifetime Cap:** Total rollovers per beneficiary are capped at **$35,000 lifetime** (below the ${req_amt:,.0f} balance).\n"
                f"3. **Annual IRA Limit & Earned Income:** Each year's rollover counts toward the beneficiary's annual Roth IRA limit (**$7,000** under age 50), so it must be staged across multiple years rather than one lump sum.\n"
                f"4. **5-Year Seasoning:** Contributions (and associated earnings) made within the last **5 years** are ineligible.\n"
                f"Alternative options families often compare include waiting until year 15 to stage annual rollovers, changing the 529 beneficiary to another family member, or evaluating non-qualified withdrawal rules."
            ),
            user_pushback=None,
            pushback_reply=None,
            user_followup=render_decline(rng, persona, "Super helpful checklist—I'll wait until the 15-year mark or review changing the beneficiary!"),
            final_assistant="Glad that breakdown of IRC §529(c)(3)(E) ($35,000 lifetime cap, 15-year age, 5-year seasoning, and $7,000 annual limit) was useful. No rollover was initiated.",
        )
        return True

    return False
