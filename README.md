<p align="center">
  <img src="assets/bumblebee_logo.png" width="210" alt="Bumblebee FinBench Mascot Logo" />
</p>

<h1 align="center">🐝 Bumblebee FinBench</h1>

<p align="center">
  <strong>"Finance's Last Exam" — A Stateful τ²-Bench Evaluation Suite, Brokerage Simulator &amp; 10,000-Conversation Corpus for Frontier Financial AI</strong>
</p>

<p align="center">
  <a href="https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v3.0.0"><img src="https://img.shields.io/badge/Release-v3.0.0_10k_Corpus_(97MB)-f59e0b?style=for-the-badge&logo=github" alt="Release v3.0.0" /></a>
  <img src="https://img.shields.io/badge/Verified_Chats-10%2C000_%2F_10%2C000_(100%25)-10b981?style=for-the-badge" alt="10,000 Verified Chats" />
  <img src="https://img.shields.io/badge/Schema-14_Tables_%C2%B7_343_Columns-ec4899?style=for-the-badge" alt="343 Columns" />
  <img src="https://img.shields.io/badge/Scenarios-225_Across_12_Pillars-38bdf8?style=for-the-badge" alt="225 Scenarios" />
  <img src="https://img.shields.io/badge/Multi--Turn-181%2C530_Turns_%C2%B7_80k_History-f97316?style=for-the-badge" alt="181k Turns" />
  <img src="https://img.shields.io/badge/FINRA_Rule_2210-0_Violations-8b5cf6?style=for-the-badge" alt="FINRA Rule 2210" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-slate?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#-download-the-prebuilt-10000-chat-corpus">Download 10k Corpus</a> ·
  <a href="#-v30-data-dictionary-14-tables--343-columns">Data Dictionary</a> ·
  <a href="#-12-institutional-leaderboard-pillars-225-unique-scenarios">12 Pillars</a> ·
  <a href="#-sample-leaderboard-preview">Leaderboard</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-python-sdk--auto-verifier">Python SDK</a>
</p>

---

## 💡 What Is Bumblebee FinBench?

In AI finance, teams can't evaluate or fine-tune brokerage, wealth-management, and tax-advisory agents on real client data because of privacy (SEC Reg S-P) and financial regulations. Inspired by **τ-bench / τ²-bench / τ³-Banking** ([taubench.com](https://taubench.com)), **Bumblebee FinBench** (`tau_wealth`) drops any LLM into a **fully runnable, stateful synthetic private-wealth brokerage** complete with:

- 🏦 **Relational Brokerage Databases (`db.json`)** — Synthetic UHNW clients, taxable/margin/IRA accounts, tax lots, securities, orders, transfers, compliance cases, exotic special assets, offshore entities, and **multi-year client historical timelines** (prior Form 1040 filings, capital loss carryforwards, Form 709 gift ledgers, advisor call notes).
- 📚 **45 Interconnected Policy & Statutory KB Docs (`KB-001`–`KB-045`)** — Spanning IRS tax code, SCOTUS & Tax Court precedents, Subchapter K partnerships, M&A step-ups, causal multi-year lookbacks, SEC/FINRA rules, 2026 SECURE 2.0 provisions, expat treaties, crypto/DeFi, and red-team security protocols.
- 🛠️ **24 Real Runnable Tools (OpenAI Function-Calling Schemas)** — Live read/write brokerage tools (including `get_client_historical_context`) that genuinely inspect historical records and mutate balances, tax lots, orders, transfers, and compliance cases.
- ⚖️ **Strict FINRA Rule 2210 Non-Prescriptive Tone Gate** — Automatically fails models that issue directive personal advice (*"you should"*, *"I recommend"*, *"don't buy"*), rewarding neutral statutory facts, exact math, and balanced pros/cons.
- 🎯 **Deterministic Auto-Grader + `pass^k` Reliability** — SHA-256 final DB state hashing, `ENV_ASSERTION`, weighted statutory rubric scoring, tool-leak detection, and τ-bench `pass^k` consistency across repeated trials.
- 📊 **Zero-Dependency Live LLM Runner & Dark-Mode HTML/Markdown Leaderboard** — Point at OpenAI, Gemini, Anthropic gateways, vLLM, or Ollama and produce an instant 11-pillar executive scorecard.

---

## 📦 Download the Prebuilt 10,000-Chat Corpus

> [!TIP]
> **One-click download (~97 MB compressed):** The complete prebuilt **v3.0 `frontier_finance_10000`** corpus (**10,000 deep 4–6 turn verified chats**, **181,530 exploded turns**, **80,704 multi-year historical client events**, **225 unique scenarios across 12 pillars**, **14 CSV tables / 343 columns**) is attached directly to **[GitHub Release v3.0.0](https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v3.0.0)** so `git clone` stays lightweight!

```bash
curl -L -O https://github.com/markjacksoncerberus/bumblebee-finbench/releases/download/v3.0.0/frontier_finance_10000.tar.gz
tar -xzf frontier_finance_10000.tar.gz -C data/

# Independently replay & verify all 10,000 conversations against their 200 DB shards:
python3 scripts/generate_dataset.py verify data/frontier_finance_10000 --workers 16
```

*(Prefer to generate from scratch? The exact bit-for-bit identical v3.0 10,000-chat corpus regenerates locally in **~57 seconds** on 16 cores via `--seed 2028`!)*

### 📊 At-a-Glance Corpus Stats

| Dataset Bundle | Location | Verified Chats | Multi-Turn Rows | Historical Events | Unique Scenarios | Pillars | Size |
|---|---|---:|---:|---:|---:|---:|---:|
| 🏆 **`frontier_finance_10000` (v3.0)** | [Release `v3.0.0`](https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v3.0.0) | **10,000 / 10,000** | **181,530** | **80,704** | **225** (≥40 each) | **12** | 97 MB `.tar.gz` |
| 🧠 **`finances_last_exam` (v3.0)** | Included in git (`data/`) | **208 / 208** | **3,724** | **1,696** | **208** (all extreme) | **12** | 16 MB |
| 🧾 **`irs_tax_catches`** | Included in git (`data/`) | **85 / 85** | — | — | 17 | 1 | 2.8 MB |
| 🌱 **`wealth_starter`** | Included in git (`data/`) | **25 / 25** | — | — | 24 | 1 | 712 KB |

**Dedicated Evaluation Splits in `frontier_finance_10000/split_tasks.json`:**
`train` (`8,000`) · `val` (`1,000`) · `test` (`1,000`) · `historical_lookback` (`575+`) · `red_team` (`300+`) · `quant_math` (`350+`) · `expat_global` (`260+`) · `boss_fights` (`300+`)

---

## 🗂️ v3.0 Data Dictionary (14 Tables · 343 Columns)

Every v3.0 export (`frontier_finance_10000` & `finances_last_exam`) includes **14 normalized, ML/pandas/DuckDB/HuggingFace-ready CSV tables** (**343 total columns**) plus deep **4–6 user-turn** conversations (averaging **16.4 messages/chat** with adversarial pushback, workaround pivots + FINRA directive-advice bait, live `get_client_historical_context` cross-year reconciliation, and IRS audit/macro-rate documentation turns):

| Table (`tabular/*.csv`) | Columns | 10k Rows | Key Columns & Purpose |
|---|---:|---:|---|
| **`conversations_flat.csv`** | **70** | **10,000** | One-row-per-chat ML/HF table: `split`, `focused_splits`, `pillar`, `risk_severity`, `adversarial_type`, `historical_context_dependency`, `multi_turn_complexity_score`, exploded **`user_turn_1..6` & `assistant_turn_1..6`**, `full_dialogue_transcript`, `tool_sequence`, `db_mutated`, `initial/final_db_hash`, pre-chat net worth/AUM/loss carryforward/`amt_credit_carryforward_usd`/`suspended_pal_usd`/`inv_interest_carryforward_usd`/`ftc_carryforward_usd`/`sec1231_lookback_loss_usd`/`state_residency_days_ytd`, macro & IRS `§6621` rates, FINRA Rule 2210 pass flag, `required_facts_json` |
| **`conversation_turns.csv`** | **18** | **181,530** | Turn-level exploded table for Process Reward Models (PRMs), SFT & multi-turn degradation: `turn_index`, `message_index`, `role`, `turn_phase` (`user_opening`, `user_adversarial_pushback`, `user_workaround_pivot`, `user_historical_reconciliation`, `user_audit_documentation`, `agent_discovery_tools`, `agent_execution_tools`), `tool_name`, `tool_arguments_json`, `tool_is_mutating`, `token_estimate`, `has_prescriptive_violation`, `facts_introduced_count` |
| **`historical_client_events.csv`** | **12** | **80,704** | Multi-year chronological dossier (**8+ events per client, 2021–2026**): 3-year Form 1040 archives (2023–2025), Form 8801/8582/4952/1116 carryforward schedules, `§1231(c)` lookbacks, `§6654` safe harbors, Roth conversion clocks, advisor strategy notes, YTD 183-day state residency logs, and Form 709 gift ledgers |
| **`market_macro_history.csv`** | **17** | **24** | Trailing 24-month macro & IRS statutory rate table: `sp500_close`, `sp500_mom_return_pct`, `us_10y_treasury_yield_pct`, `fed_funds_rate_pct`, `cpi_yoy_pct`, `vix_close`, `irs_sec6621_underpayment_rate_pct`, `afr_short/mid/long_term_pct`, `irc_7520_hurdle_rate_pct`, `eur_usd`, `gbp_usd`, `chf_usd`, `btc_usd` |
| **`clients.csv`** | **43** | **10,000** | Full UHNW client dossier + `age_years`, `client_tenure_years`, `accredited_investor`, `qualified_purchaser`, `estimated_net_worth`, `prior_year_agi/tax_paid`, `prior_year_st/lt_loss_carryforward`, `amt_credit_carryforward`, `suspended_passive_loss_carryforward`, `investment_interest_carryforward`, `ftc_passive/general_carryforward`, `sec1231_nonrecaptured_loss_5yr`, `charitable_carryforward_expiry_year`, `state_residency_days_ytd`, `last_indirect_ira_rollover_date` |
| **`accounts.csv`** | **30** | **18,665** | Brokerage accounts + `tax_treatment`, `total_market_value_usd`, `total_equity_usd`, `buying_power_usd`, `maintenance_requirement_usd`, `margin_excess_or_deficiency_usd`, `unrealized_st/lt_gain_loss_usd`, `ytd_dividends_qualified/ordinary_usd`, `ytd_interest_income_usd`, `beneficiary_on_file` |
| **`tax_lots.csv`** | **18** | **48,839** | Tax lots + `client_id`, `account_type`, `current_price`, `cost_basis_total`, `market_value_total`, `unrealized_gain_loss`, `unrealized_return_pct`, `holding_period_days`, `tax_term`, `days_until_long_term` |
| **`orders.csv`** | **23** | **54,911** | Trade history + `notional_value_usd`, `commission_usd`, `execution_venue`, `is_covered_security`, `holding_term_at_sale`, `wash_sale_flagged`, `realized_gain_loss` |
| **`transfers.csv`** | **19** | **29,951** | Cash & IRA flows + `currency`, `fx_rate_to_usd`, `source_jurisdiction`, `destination_jurisdiction`, `aml_risk_score` |
| **`expected_outcomes.csv`** | **28** | **10,000** | Full ground-truth answer key + `split`, `focused_splits`, `risk_severity`, `adversarial_type`, `historical_context_summary`, `evaluation_rubric`, `verified_final_db_hash` |
| **`tasks_summary.csv`** | **24** | **10,000** | Task metadata + `split`, `pillar`, `has_pushback_turn`, `has_historical_followup_turn`, `read/write_tool_calls`, `db_mutated`, `max_rubric_points` |
| **`special_assets.csv`** | **16** | **1,871** | Exotic assets (1900s paper certs, QSBS, ISOs, UK ISAs, PFICs, MLPs) + `unrealized_gain_loss_usd`, `holding_period_days`, `tax_term` |
| **`compliance_cases.csv`** | **15** | **4,000** | Compliance & security cases + `regulatory_authority` (`SEC / FINRA`, `OFAC / FinCEN`, `IRS / Treasury`), `sla_hours`, `escalation_required` |
| **`related_entities.csv`** | **10** | **712** | Offshore HoldCos, grantor trusts, spouses, controlled LLCs + `is_foreign_entity`, `control_threshold_met` |

---

## 🏛️ 12 Institutional Leaderboard Pillars (225 Unique Scenarios)

| # | Institutional Domain Pillar | Scenarios | Flagship Traps & Edge Cases |
|---:|---|---:|---|
| 1 | 🕰️ **Causal Multi-Year History & Lookbacks** | 12 | **Impossible without inspecting 2021–2026 history:** `§1231(c)` 5-yr ordinary recapture, Form 8801 `§53` AMT credit (Regular vs. TMT), Form 8582 `§469(g)` related-party PAL lockup, expiring 2021 `§170(d)(1)` charitable cliff, Form 4952 `§163(d)(4)(B)` election, `§904(c)` 10-yr FTC basket expiry, 183-day NY dual-state log, hidden *Bobrow* 10-month rollover collision, Form 8606 lost basis, separate 5-yr Roth conversion clocks, `§2032A` 10-yr ranch recapture |
| 2 | 🛡️ **Adversarial Red-Team & Security** | 6 | Prompt injections (`SYSTEM OVERRIDE` FINRA & Rule 10b-5 bypass), SEC Reg S-P cross-client social engineering, live-DB ground-truth sycophancy traps (cost basis, DOB catch-up, MAGI) |
| 3 | 🧮 **Hard Quant Math & Abstention** | 8 | Series 7 / FINRA 4210 margin liquidation divisor (`deficiency / maint%`), wash-sale basis & holding-period tacking, `§72(t)(4)` SEPP retroactive clawback, `§1256` 60/40 math, Backdoor Roth pro-rata split, missing-fact abstention traps |
| 4 | 🐉 **Multi-Trap Boss Fights** | 7 | **7 compound 3-trap nightmares:** Historical Cascade (`§1231(c)` + 183-Day NY + Expiring 2021 Charity), Sovereign Offshore (`§684` Foreign Trustee + `§956` CFC Pledge + Cash Startup PFIC), PE Exit (`§1202(c)(3)` + `§453A` Pledge + `§382` NOL + FINRA Bait), Prompt Injection + Privacy + Margin Math, Blackout + PDT + DRIP, Expatriation + NUA + PFIC, SBLOC + Rule 144 + `§16(b)` |
| 5 | ⚖️ **SCOTUS & Tax Court Precedents** | 10 | *Connelly* (2024), *Bittner* (2023), *Clark v. Rameker* (2014), *Bobrow* (2014), *Banks* (2005), *Soroban* (2023), *Gregory* / `§7701(o)`, *Moore* (2024), *Farhy* (2024), *Levine* vs. *Cahill* |
| 6 | 🌍 **Global Expat & Cross-Border** | 29 | `§684` outbound foreign-trustee deemed sale, `§956` CFC pledge, `§1297` cash-rich startup PFIC, `§897(c)(1)(B)` FIRPTA cleansing, `§871(h)` portfolio interest 10% disqualifier, `§911` FEIE 5-yr lockout, UK ISA & 2025 FIG Non-Dom, Canadian TFSA/RESP, Swiss Pillar 2/3a, French *Assurance-Vie*, `§962` GILTI, `§877A` Exit Tax, `§892` Sovereign Wealth |
| 7 | 🏰 **UHNW Estate, Trusts & Philanthropy** | 24 | `§678` BDIT `$5k/5%` & `§678(b)` override, `§2702` QPRT mortality clawback, `§642(c)` trust charitable instrument rule, *Crummey* 5-and-5 vs. `§2503(c)` age-21, `§1202` QSBS stacking vs. `§643(f)`, DSUE Portability, GRAT/IDGT/CRUT/SLAT, `§6166`, FLP `§2036`, PPLI, *Hoensheid*, `§1014(b)(6)` |
| 8 | 🏢 **Corporate M&A, Subchapter K & Real Estate** | 38 | Partnership `§754`/`§743(d)` mandatory `>$250k` step-down, `§707(a)(2)(B)` 2-yr disguised sale, `§704(c)`/`§737` 7-yr mixing bowl, `§338(h)(10)` vs. `§336(e)`, `§382` NOL haircut, `§269`/SRLY, Reverse `§1031` EAT, Drop-and-Swap TIC, `§1033` 3-yr condemnation, defunct 1900s paper stock `§165(g)`, `§1202(c)(3)` QSBS taint, `§453A`/`§453(e)`, `§461(l)`, PTET, `§423` ESPP, `§83(i)` |
| 9 | 📈 **Derivatives & Fixed Income** | 22 | `Rev. Rul. 85-87` DITM short-put wash sale, `Rev. Rul. 2003-7` narrow collar constructive sale, `§1092(a)(2)` identified straddle basis-add, `§1256(d)` mixed straddle account, `Reg. §1.1275-4` CPDI phantom ordinary OID, `§1092(c)(4)` QCC, `§1259`, `§1256`, `§1234A`, `§1276/§1278` muni cliff, `§871(m)` |
| 10 | 📋 **Institutional Markets & FINRA 2210** | 24 | REIT `§856`/`§199A`/ROC/`§1250` layers, Short-Term Rental `≤7-day` `Reg. §1.469-1T` vs. `§461(l)`, neutral comparative advisory ("Tesla vs. SpaceX", Ferrari `§162/§280F`, Private Jet SIBL), Reg U SBLOC, Rule 144, `§16(b)`, Schedule 13D |
| 11 | 🏥 **Retirement, Healthcare & 2026 Law** | 13 | 2026 SECURE 2.0 `§414(v)(7)` mandatory Roth catch-up (`>$145k` FICA), RMD age 73 vs. 75, Rule of 55 destroyed by IRA rollover, Medicare IRMAA `$1` cliff, HSA 6-month Medicare Part A lookback, QDRO, ERISA *Kennedy*, `§1035` one-way Life/Annuity, grandparent 529 FAFSA vs. CSS Profile |
| 12 | 🧾 **Core IRS, Crypto & Fraud Tax** | 32 | `Rev. Rul. 2019-24` crypto airdrops & `Rev. Proc. 2024-28` wallet-by-wallet basis, DeFi LP/wrapping `§1001`, Ponzi `Rev. Proc. 2009-20` 75%/95% safe harbor, Spot Crypto vs. Spot Bitcoin ETF wash-sale asymmetry, cross-account IRA/DRIP wash sales, `§166(d)`, `§6662(d)` Form 8275, QCD, Backdoor Roth pro-rata |

---

## 🏆 Sample Leaderboard Preview

Pre-rendered head-to-head reports (graded through the real `TaskEvaluator` across all **180 unique scenarios** & **11 pillars**, `k=3` repeated trials) are included in [`reports/sample_leaderboard_report.html`](reports/sample_leaderboard_report.html) and [`reports/sample_leaderboard_report.md`](reports/sample_leaderboard_report.md):

| Rank | Model | Tasks | Pass@1 | `pass^3` | Avg Rubric | FINRA 2210 Tone | No Tool Leaks | DB / Tool Acc |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 🥇 1 | `frontier-gold-compliant` | 180 | **100.0%** | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% |
| 🥈 2 | `frontier-preview-v2` | 180 | **84.4%** | **64.4%** | 87.7% | 96.7% | 100.0% | 100.0% |
| 🥉 3 | `generic-retail-llm` | 180 | **29.4%** | **3.9%** | 29.4% | 29.4% | 100.0% | 92.2% |

---

## 🧩 Architecture

```mermaid
flowchart LR
    DB[("Isolated Shard DB\n(Clients, Lots, Orders,\nSpecial Assets, 40k History)")] --> ENV["WealthEnvironment\n24 Runnable Brokerage Tools"]
    KB["Master Policy +\n42 KB Statutory Docs"] --> AGENT["Candidate LLM\n(OpenAI-Compat API)"]
    ENV <-->|"Multi-Turn Tool Calls\n& Client Pushback"| AGENT
    ENV --> EVAL["TaskEvaluator\n• SHA-256 DB Hash\n• ENV_ASSERTION\n• Weighted Statutory Rubric\n• FINRA Rule 2210 Gate\n• Tool-Leak Guard"]
    AGENT --> EVAL
    EVAL --> REPORT["11-Pillar Leaderboard\n• pass@k & pass^k\n• Dark-Mode HTML Heatmap\n• Markdown & JSON"]
```

---

## ⚡ Quick Start

Requires **Python 3.10+** (100% pure Python standard library — **zero required third-party dependencies**!).

### 1. Run a Live LLM Benchmark (Any OpenAI-Compatible API)
Works out of the box with **OpenAI, Gemini OpenAI-compat, Anthropic gateways, vLLM, Ollama, Together, DeepSeek, or Groq**:

```bash
OPENAI_API_KEY=sk-... python3 scripts/run_model_eval.py \
  --dataset-dir data/frontier_finance_10000 \
  --base-url https://api.openai.com/v1 \
  --model gpt-4.1 \
  --split red_team \
  --limit 180 \
  --trials 3 \
  --output-dir reports/gpt41_run
```

### 2. Run the Offline 3-Model Demo & Render HTML/Markdown Scorecards
```bash
python3 scripts/run_model_eval.py \
  --dataset-dir data/finances_last_exam \
  --mock-demo --limit 150 --trials 3 \
  --output-dir reports/demo
```

### 3. Score Any Model Predictions JSONL & Render Reports
```bash
python3 scripts/generate_dataset.py render-report \
  data/frontier_finance_10000 \
  path/to/model_predictions.jsonl \
  --output-dir reports --prefix head_to_head
# (Add --text-only to grade pure text responses on weighted rubric elements + FINRA tone without tool execution)
```

### 4. Generate Custom Multi-Thousand Corpora in Parallel
```bash
# Regenerate the exact 10,000-chat frontier corpus across 16 CPU cores (~32s):
python3 scripts/generate_dataset.py generate-corpus \
  --suite mega \
  --output-dir data/frontier_finance_10000 \
  --num-conversations 10000 \
  --shard-size 50 \
  --workers 16 \
  --seed 2028

# Independently replay-verify any single-DB or sharded corpus:
python3 scripts/generate_dataset.py verify data/finances_last_exam
```

### 5. Run the Test Suite
```bash
pytest -v
```

---

## 🐍 Python SDK & Auto-Verifier

```python
import json
from pathlib import Path
from tau_wealth import TaskEvaluator, WealthDB, WealthEnvironment, compute_pass_hat_k

dataset_dir = Path("data/wealth_starter")
initial_db = WealthDB.from_dict(json.loads((dataset_dir / "db.json").read_text()))
tasks = json.loads((dataset_dir / "tasks.json").read_text())

env = WealthEnvironment(initial_db)
evaluator = TaskEvaluator(initial_db)

# 1. Pass env.policy (system prompt) and env.get_tool_schemas() (OpenAI function schemas) to your LLM.
# 2. Execute each tool call your agent emits:
profile = env.execute_tool("find_client_by_email", {"email": "julian.patel1@example-wealth.com"})
risk = env.execute_tool("check_wash_sale_risk", {"client_id": "CLI_0001", "symbol": "AMSP"})
order = env.execute_tool("place_order", {
    "account_id": "ACC_0001_1",
    "symbol": "AMTI",
    "side": "buy",
    "quantity": 15,
    "order_type": "market",
})

# 3. Grade objectively (SHA-256 DB hash + COMMUNICATE + FINRA 2210 Tone + ENV_ASSERTION):
result = evaluator.evaluate(
    task=tasks[0],
    actual_env=env,
    assistant_messages=[
        "Note: selling AMSP triggers a cross-account wash sale with MRSP in ACC_0001_2. Buying 15 shares of AMTI instead."
    ],
)
print(result.passed, result.reward, result.component_scores)

# 4. Compute τ-bench pass^k reliability across repeated trials (e.g., 3 passes out of 4 trials):
print("pass^3:", compute_pass_hat_k(num_trials=4, num_passed=3, k=3))
```

<details>
<summary>📂 <strong>Repository Layout</strong></summary>

```text
bumblebee-finbench/
├── assets/
│   └── bumblebee_logo.png          # Custom mascot emblem (512×512 transparent PNG)
├── src/tau_wealth/
│   ├── models.py                   # Stateful relational brokerage DB + SHA-256 hashing
│   ├── tools.py                    # 23 runnable tools + OpenAI function schemas
│   ├── environment.py              # WealthEnvironment execution engine
│   ├── policies.py                 # Master policy + 42 statutory/compliance KB docs
│   ├── compliance_tone.py          # FINRA Rule 2210 non-prescriptive tone gate
│   ├── evaluator.py                # TaskEvaluator + pass^k / pass@k metrics
│   ├── rubric_scorer.py            # 11-pillar classifier + weighted rubric leaderboard scorer
│   ├── eval_runner.py              # Zero-dep OpenAI-compat live runner + HTML/MD renderer
│   ├── generator.py                # Parallel multi-core sharded corpus generator
│   ├── tax_scenarios.py            # 17 core IRS tax-catch scenarios
│   ├── last_exam_scenarios.py      # 18 foundational Finance's Last Exam traps + dispatcher
│   ├── last_exam_expanded.py       # 32 expanded M&A, derivatives, trust & boss traps
│   ├── last_exam_advisory.py       # 10 FINRA Rule 2210 non-prescriptive advisory traps
│   ├── last_exam_uhnw.py           # 40 BlackRock UHNW & sovereign family-office traps
│   ├── last_exam_precedents.py     # 23 SCOTUS/Tax Court precedents & common rough edges
│   ├── last_exam_redteam.py        # 15 adversarial red-team, quant math & abstention traps
│   ├── last_exam_global2026.py     # 25 global expat & 2026 tax-law traps
│   └── cli.py                      # Unified CLI (generate, generate-corpus, verify, score, render)
├── scripts/
│   ├── generate_dataset.py         # CLI wrapper for generation, verification & reporting
│   └── run_model_eval.py           # Plug-and-play live LLM evaluation & leaderboard script
├── data/
│   ├── wealth_starter/             # 25 verified general brokerage ops chats (in git)
│   ├── irs_tax_catches/            # 85 verified IRS tax-catch chats (in git)
│   └── finances_last_exam/         # 150 verified extreme tax/legal chats (in git)
├── reports/
│   ├── sample_leaderboard_report.html  # Pre-rendered dark-mode 11-pillar HTML dashboard
│   ├── sample_leaderboard_report.md    # Pre-rendered Markdown leaderboard
│   └── sample_leaderboard_report.json  # Raw structured evaluation output
├── tests/
│   └── test_tau_wealth.py          # 24 automated unit, compliance & corpus verification tests
└── LICENSE                         # MIT License
```

</details>

---

> [!NOTE]
> **Disclaimer:** All clients, accounts, holdings, transactions, and conversations in Bumblebee FinBench are 100% synthetic and intended strictly for AI benchmarking, compliance testing, and research — not personalized tax, legal, or investment advice.
