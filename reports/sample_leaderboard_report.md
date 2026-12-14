# Finance's Last Exam (`tau-wealth`) — Model Evaluation Leaderboard

- **Dataset:** `data/frontier_finance_10000`
- **Evaluation Mode:** `mock_demo_3_models`
- **Models Compared:** `3`
- **Repeated Trials (`k`):** `3` (`pass^k` consistency enabled)

## Overall Head-to-Head Ranking

| Rank | Model | Tasks | Pass@1 | pass^3 | Avg Rubric | FINRA Tone | No Tool Leaks | DB / Tool Acc |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `frontier-gold-compliant` | 180 | **100.0%** | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% |
| 2 | `frontier-preview-v2` | 180 | **84.4%** | **64.4%** | 87.7% | 96.7% | 100.0% | 100.0% |
| 3 | `generic-retail-llm` | 180 | **29.4%** | **3.9%** | 29.4% | 29.4% | 100.0% | 92.2% |

## Pillar-by-Pillar Pass Rate Matrix (11 Institutional Pillars)

| Domain Pillar | `frontier-gold-compliant` | `frontier-preview-v2` | `generic-retail-llm` |
|---|---:|---:|---:|
| **Adversarial Red-Team & Security** | 100.0% (6) | 66.7% (6) | 50.0% (6) |
| **Core IRS & Brokerage Tax** | 100.0% (30) | 90.0% (30) | 36.7% (30) |
| **Corporate M&A, PE & Exec Comp** | 100.0% (28) | 85.7% (28) | 21.4% (28) |
| **Institutional Markets & FINRA 2210** | 100.0% (22) | 86.4% (22) | 36.4% (22) |
| **SCOTUS & Tax Court Precedents** | 100.0% (10) | 80.0% (10) | 30.0% (10) |
| **Multi-Trap Boss Fights** | 100.0% (4) | 100.0% (4) | 0.0% (4) |
| **Derivatives & Fixed Income** | 100.0% (17) | 88.2% (17) | 5.9% (17) |
| **Hard Quant Math & Abstention** | 100.0% (8) | 87.5% (8) | 37.5% (8) |
| **Retirement, Healthcare & 2026 Law** | 100.0% (13) | 84.6% (13) | 46.1% (13) |
| **Global Expat & Cross-Border** | 100.0% (23) | 82.6% (23) | 26.1% (23) |
| **UHNW Estate, Trusts & Philanthropy** | 100.0% (19) | 73.7% (19) | 31.6% (19) |
