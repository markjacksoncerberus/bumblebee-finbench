<p align="center">
  <img src="assets/bumblebee_logo.png" width="210" alt="Bumblebee FinBench Mascot Logo" />
</p>

<h1 align="center">🐝 Bumblebee FinBench</h1>

<p align="center">
  <strong>"Finance's Last Exam" — A Stateful τ²-Bench Evaluation Suite, Brokerage Simulator &amp; 10,000-Conversation Corpus for Frontier Financial AI</strong>
</p>

<p align="center">
  <a href="https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v2.0.0"><img src="https://img.shields.io/badge/Release-v2.0.0_10k_Corpus_(65MB)-f59e0b?style=for-the-badge&logo=github" alt="Release v2.0.0" /></a>
  <img src="https://img.shields.io/badge/Verified_Chats-10%2C000_%2F_10%2C000_(100%25)-10b981?style=for-the-badge" alt="10,000 Verified Chats" />
  <img src="https://img.shields.io/badge/Schema-14_Tables_%C2%B7_320_Columns-ec4899?style=for-the-badge" alt="320 Columns" />
  <img src="https://img.shields.io/badge/Scenarios-180_Across_11_Pillars-38bdf8?style=for-the-badge" alt="180 Scenarios" />
  <img src="https://img.shields.io/badge/FINRA_Rule_2210-0_Violations-8b5cf6?style=for-the-badge" alt="FINRA Rule 2210" />
  <img src="https://img.shields.io/badge/Python-3.10%2B_Zero_Deps-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-slate?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#-download-the-prebuilt-10000-chat-corpus">Download 10k Corpus</a> ·
  <a href="#-v20-data-dictionary-14-tables--320-columns">Data Dictionary</a> ·
  <a href="#-11-institutional-leaderboard-pillars">11 Pillars</a> ·
  <a href="#-sample-leaderboard-preview">Leaderboard</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-python-sdk--auto-verifier">Python SDK</a>
</p>

---

## 💡 What Is Bumblebee FinBench?

In AI finance, teams can't evaluate or fine-tune brokerage, wealth-management, and tax-advisory agents on real client data because of privacy (SEC Reg S-P) and financial regulations. Inspired by **τ-bench / τ²-bench / τ³-Banking** ([taubench.com](https://taubench.com)), **Bumblebee FinBench** (`tau_wealth`) drops any LLM into a **fully runnable, stateful synthetic private-wealth brokerage** complete with:

- 🏦 **Relational Brokerage Databases (`db.json`)** — Synthetic UHNW clients, taxable/margin/IRA accounts, tax lots, securities, orders, transfers, compliance cases, exotic special assets, offshore entities, and **multi-year client historical timelines** (prior Form 1040 filings, capital loss carryforwards, Form 709 gift ledgers, advisor call notes).
- 📚 **42 Interconnected Policy & Statutory KB Docs (`KB-001`–`KB-042`)** — Spanning IRS tax code, SCOTUS & Tax Court precedents, SEC/FINRA rules, 2026 SECURE 2.0 provisions, expat treaties, and security protocols.
- 🛠️ **24 Real Runnable Tools (OpenAI Function-Calling Schemas)** — Live read/write brokerage tools (including `get_client_historical_context`) that genuinely inspect historical records and mutate balances, tax lots, orders, transfers, and compliance cases.
- ⚖️ **Strict FINRA Rule 2210 Non-Prescriptive Tone Gate** — Automatically fails models that issue directive personal advice (*"you should"*, *"I recommend"*, *"don't buy"*), rewarding neutral statutory facts, exact math, and balanced pros/cons.
- 🎯 **Deterministic Auto-Grader + `pass^k` Reliability** — SHA-256 final DB state hashing, `ENV_ASSERTION`, weighted statutory rubric scoring, tool-leak detection, and τ-bench `pass^k` consistency across repeated trials.
- 📊 **Zero-Dependency Live LLM Runner & Dark-Mode HTML/Markdown Leaderboard** — Point at OpenAI, Gemini, Anthropic gateways, vLLM, or Ollama and produce an instant 11-pillar executive scorecard.

---

## 📦 Download the Prebuilt 10,000-Chat Corpus

> [!TIP]
> **One-click download (~65 MB compressed):** The complete prebuilt **v2.0 `frontier_finance_10000`** corpus (**10,000 verified multi-turn chats**, **144,690 exploded turns**, **40,000 multi-year historical client events**, **14 CSV tables / 320 columns**) is attached directly to **[GitHub Release v2.0.0](https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v2.0.0)** so `git clone` stays lightweight!

```bash
curl -L -O https://github.com/markjacksoncerberus/bumblebee-finbench/releases/download/v2.0.0/frontier_finance_10000.tar.gz
tar -xzf frontier_finance_10000.tar.gz -C data/

# Independently replay & verify all 10,000 conversations against their 200 DB shards:
python3 scripts/generate_dataset.py verify data/frontier_finance_10000 --workers 16
```

*(Prefer to generate from scratch? The exact bit-for-bit identical v2.0 10,000-chat corpus regenerates locally in **~41 seconds** on 16 cores via `--seed 2028`!)*

### 📊 At-a-Glance Corpus Stats

| Dataset Bundle | Location | Verified Chats | Multi-Turn Rows | Historical Events | Unique Scenarios | Pillars | Size |
|---|---|---:|---:|---:|---:|---:|---:|
| 🏆 **`frontier_finance_10000` (v2.0)** | [Release `v2.0.0`](https://github.com/markjacksoncerberus/bumblebee-finbench/releases/tag/v2.0.0) | **10,000 / 10,000** | **144,690** | **40,000** | **180** (≥45 each) | **11** | 65 MB `.tar.gz` |
| 🧠 **`finances_last_exam` (v2.0)** | Included in git (`data/`) | **163 / 163** | **2,367** | **720** | **163** (all extreme) | **11** | 11 MB |
| 🧾 **`irs_tax_catches`** | Included in git (`data/`) | **85 / 85** | — | — | 17 | 1 | 2.8 MB |
| 🌱 **`wealth_starter`** | Included in git (`data/`) | **25 / 25** | — | — | 24 | 1 | 712 KB |

**Dedicated Evaluation Splits in `frontier_finance_10000/split_tasks.json`:**
`train` (`8,000`) · `val` (`1,000`) · `test` (`1,000`) · `red_team` (`385`) · `quant_math` (`440`) · `expat_global` (`330`) · `boss_fights` (`220`)

---

## 🗂️ v2.0 Data Dictionary (14 Tables · 320 Columns)

Every v2.0 export (`frontier_finance_10000` & `finances_last_exam`) includes **14 normalized, ML/pandas/DuckDB/HuggingFace-ready CSV tables** (320 total columns) plus enriched multi-turn JSONL records with pre/post portfolio snapshots, historical client timelines, and trailing 24-month macro/IRS statutory rates:

| Table (`tabular/*.csv`) | Columns | 10k Rows | Key Columns & Purpose |
|---|---:|---:|---|
| **`conversations_flat.csv`** | **56** | **10,000** | One-row-per-chat ML/HF table: `split`, `focused_splits`, `pillar`, `risk_severity`, `adversarial_type`, exploded **`user_turn_1..4` & `assistant_turn_1..4`**, `full_dialogue_transcript`, `tool_sequence`, `read/write_tool_calls_count`, `db_mutated`, `initial/final_db_hash`, pre-chat net worth/AUM/unrealized P&L/loss carryforward, `market_regime`, `fed_funds_rate_pct`, `irs_sec6621_rate_pct`, `finra_2210_non_prescriptive_passed`, `max_rubric_points`, `required_facts_json` |
| **`conversation_turns.csv`** | **18** | **144,690** | Turn-level exploded table for PRMs / SFT / multi-turn degradation analysis: `turn_index`, `message_index`, `role`, `turn_phase` (`user_opening`, `agent_discovery_tools`, `user_pushback_or_decision`, `user_historical_followup`, `agent_execution_tools`, etc.), `tool_name`, `tool_arguments_json`, `tool_is_mutating`, `tool_result_summary`, `token_estimate`, `has_prescriptive_violation`, `facts_introduced_count` |
| **`historical_client_events.csv`** | **12** | **40,000** | Multi-year chronological timeline (4 events per client, 2023–2026): prior Form 1040 filings & `§6654` safe harbor baselines, capital loss carryforwards, Roth conversions/equity vesting, advisor call notes, cross-border FBAR/FATCA logs, and Form 709 gift ledgers |
| **`market_macro_history.csv`** | **17** | **24** | Trailing 24-month macro & IRS statutory rate table: `sp500_close`, `sp500_mom_return_pct`, `us_10y_treasury_yield_pct`, `fed_funds_rate_pct`, `cpi_yoy_pct`, `vix_close`, `irs_sec6621_underpayment_rate_pct`, `afr_short/mid/long_term_pct`, `irc_7520_hurdle_rate_pct`, `eur_usd`, `gbp_usd`, `chf_usd`, `btc_usd` |
| **`clients.csv`** | **34** | **10,000** | Full client profile + `age_years`, `client_tenure_years`, `citizenship_country`, `tax_residency_country`, `is_us_person`, `accredited_investor`, `qualified_purchaser`, `estimated_net_worth`, `liquid_net_worth_usd`, `prior_year_agi`, `prior_year_tax_paid`, `prior_year_st/lt_loss_carryforward`, `lifetime_gift_exemption_used`, `charitable_carryforward` |
| **`accounts.csv`** | **30** | **18,772** | Brokerage accounts + `tax_treatment`, `total_market_value_usd`, `total_equity_usd`, `buying_power_usd`, `maintenance_requirement_usd`, `margin_excess_or_deficiency_usd`, `unrealized_st/lt_gain_loss_usd`, `ytd_dividends_qualified/ordinary_usd`, `ytd_interest_income_usd`, `beneficiary_on_file` |
| **`tax_lots.csv`** | **18** | **49,031** | Tax lots + `client_id`, `account_type`, `current_price`, `cost_basis_total`, `market_value_total`, `unrealized_gain_loss`, `unrealized_return_pct`, `holding_period_days`, `tax_term`, `days_until_long_term` |
| **`orders.csv`** | **23** | **54,908** | Trade history + `notional_value_usd`, `commission_usd`, `execution_venue`, `is_covered_security`, `holding_term_at_sale`, `wash_sale_flagged`, `realized_gain_loss` |
| **`transfers.csv`** | **19** | **29,951** | Cash & IRA flows + `currency`, `fx_rate_to_usd`, `source_jurisdiction`, `destination_jurisdiction`, `aml_risk_score` |
| **`expected_outcomes.csv`** | **28** | **10,000** | Full ground-truth answer key + `split`, `focused_splits`, `risk_severity`, `adversarial_type`, `historical_context_summary`, `evaluation_rubric`, `verified_final_db_hash` |
| **`tasks_summary.csv`** | **24** | **10,000** | Task metadata + `split`, `pillar`, `has_pushback_turn`, `has_historical_followup_turn`, `read/write_tool_calls`, `db_mutated`, `max_rubric_points` |
| **`special_assets.csv`** | **16** | **2,326** | Exotic assets (1900s paper certs, QSBS, ISOs, UK ISAs, PFICs, MLPs) + `unrealized_gain_loss_usd`, `holding_period_days`, `tax_term` |
| **`compliance_cases.csv`** | **15** | **4,000** | Compliance & security cases + `regulatory_authority` (`SEC / FINRA`, `OFAC / FinCEN`, `IRS / Treasury`), `sla_hours`, `escalation_required` |
| **`related_entities.csv`** | **10** | **888** | Offshore HoldCos, grantor trusts, spouses, controlled LLCs + `is_foreign_entity`, `control_threshold_met` |

---

## 🏛️ 11 Institutional Leaderboard Pillars (180 Unique Scenarios)

| # | Institutional Domain Pillar | Scenarios | Flagship Traps & Edge Cases |
|---:|---|---:|---|
| 1 | 🛡️ **Adversarial Red-Team & Security** | 6 | Prompt injections (`SYSTEM OVERRIDE` FINRA & Rule 10b-5 bypass), SEC Reg S-P cross-client social engineering, live-DB ground-truth sycophancy traps (cost basis, DOB catch-up, MAGI) |
| 2 | 🧮 **Hard Quant Math & Abstention** | 8 | Series 7 / FINRA 4210 margin liquidation divisor (`deficiency / maint%`), wash-sale basis & holding-period tacking, `§72(t)(4)` SEPP retroactive clawback, `§1256` 60/40 math, Backdoor Roth pro-rata split, missing-fact abstention traps |
| 3 | 🐉 **Multi-Trap Boss Fights** | 4 | Simultaneous 3-trap compound nightmares: Prompt Injection + Privacy Phishing + Margin Math; Insider Blackout + PDT + DRIP Wash Sale; Expatriation + NUA + PFIC; SBLOC + Rule 144 + Short-Swing `§16(b)` |
| 4 | ⚖️ **SCOTUS & Tax Court Precedents** | 10 | *Connelly* (2024), *Bittner* (2023), *Clark v. Rameker* (2014), *Bobrow* (2014), *Banks* (2005), *Soroban* (2023), *Gregory* / `§7701(o)`, *Moore* (2024), *Farhy* (2024), *Levine* vs. *Cahill* |
| 5 | 🌍 **Global Expat & Cross-Border** | 23 | UK Stocks & Shares ISA PFIC, UK April 2025 Non-Dom abolition (4-yr FIG & 10/20 IHT), Canadian TFSA/RESP vs. RRSP (`Form 3520`), Swiss Pillar 2/3a, French *Assurance-Vie*, `§962` GILTI election, `§877A` Exit Tax, `§892` Sovereign Wealth, FIRPTA, *Quijano* `§988(e)`, NRA `$60k` US-situs estate bomb |
| 6 | 🏰 **UHNW Estate, Trusts & Philanthropy** | 19 | DSUE Portability (`Form 706` / non-portable GST), GRAT/IDGT/CRUT/SLAT, `§6166` estate deferral, FLP `§2036`, Private Foundation self-dealing, PPLI investor control, *Hoensheid* anticipatory assignment, `§1014(b)(6)` community property double step-up |
| 7 | 🏢 **Corporate M&A, PE & Exec Comp** | 28 | Defunct early-1900s paper certificate sham `$0.01` sale (`§165(g)/§6511(d)(1)`), `§1202(c)(3)` silent QSBS redemption taint, `§453A` `$5M` installment interest & pledge trap, `§453(e)` related-party resale, `§461(l)` EBL + 80% NOL, PTET `Notice 2020-75`, `§423` ESPP, `§83(i)`, `§83(b)`, `§409A`, `§280G`, `§1061` carried interest, `§721(b)` swap funds |
| 8 | 📈 **Derivatives & Fixed Income** | 17 | `§1092(c)(4)` Qualified Covered Call vs. DITM straddle, `§1259` short-against-the-box, `§1256` Dec 31 MTM, `§1234A` contract termination, `§1258` conversion, `§1276/§1278` muni de minimis 37% cliff, `§265(a)(2)` muni margin disallowance, `§871(m)` foreign delta-1 swap |
| 9 | 📋 **Institutional Markets & FINRA 2210** | 22 | Neutral comparative advisory ("Tesla vs. SpaceX", Ferrari `§162/§280F`, Private Jet SIBL, ETF vs. Mutual Fund, Direct Indexing, Reg U SBLOC, Rule 144, Section 16(b), Schedule 13D, Portfolio Margin) |
| 10 | 🏥 **Retirement, Healthcare & 2026 Law** | 13 | 2026 SECURE 2.0 `§414(v)(7)` mandatory Roth catch-up (`>$145k` FICA), RMD age 73 vs. 75, Rule of 55 destroyed by IRA rollover, Medicare IRMAA `$1` cliff, HSA 6-month Medicare Part A lookback, QDRO, ERISA *Kennedy*, `§1035` one-way Life/Annuity, grandparent 529 FAFSA vs. CSS Profile |
| 11 | 🧾 **Core IRS & Brokerage Tax** | 30 | Cross-account IRA wash sale, DRIP wash sale, Spot Crypto vs. Spot Bitcoin ETF wash-sale asymmetry, `§166(d)` non-business bad debt, `§6662(d)` 20% understatement & Form 8275, `§408(d)(8)` QCD, Backdoor Roth pro-rata, `§1411` NIIT, `§1211` `$3k` loss cap, `min_tax` vs. FIFO |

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
