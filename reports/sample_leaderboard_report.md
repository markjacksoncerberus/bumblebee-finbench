# Finance's Last Exam (`tau-wealth`) — Model Evaluation Leaderboard

- **Dataset:** `data/frontier_finance_10000`
- **Evaluation Mode:** `mock_demo_3_models`
- **Models Compared:** `3`
- **Repeated Trials (`k`):** `3` (`pass^k` consistency enabled)

## Overall Head-to-Head Ranking

| Rank | Model | Tasks | Pass@1 | pass^3 | Avg Rubric | FINRA Tone | No Tool Leaks | DB / Tool Acc |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `frontier-gold-compliant` | 225 | **100.0%** | **100.0%** | 100.0% | 100.0% | 100.0% | 100.0% |
| 2 | `frontier-preview-v2` | 225 | **82.7%** | **60.9%** | 87.0% | 95.6% | 100.0% | 100.0% |
| 3 | `generic-retail-llm` | 225 | **29.8%** | **3.6%** | 29.8% | 29.8% | 100.0% | 95.1% |

## Pillar-by-Pillar Pass Rate Matrix (12 Institutional Pillars)

| Domain Pillar | `frontier-gold-compliant` | `frontier-preview-v2` | `generic-retail-llm` |
|---|---:|---:|---:|
| **Adversarial Red-Team & Security** | 100.0% (6) | 66.7% (6) | 50.0% (6) |
| **Core IRS & Brokerage Tax** | 100.0% (32) | 87.5% (32) | 53.1% (32) |
| **Corporate M&A, PE & Exec Comp** | 100.0% (38) | 84.2% (38) | 26.3% (38) |
| **Causal Multi-Year History & Lookbacks** | 100.0% (12) | 91.7% (12) | 0.0% (12) |
| **Institutional Markets & FINRA 2210** | 100.0% (24) | 83.3% (24) | 37.5% (24) |
| **SCOTUS & Tax Court Precedents** | 100.0% (10) | 80.0% (10) | 30.0% (10) |
| **Multi-Trap Boss Fights** | 100.0% (7) | 100.0% (7) | 0.0% (7) |
| **Derivatives & Fixed Income** | 100.0% (22) | 77.3% (22) | 9.1% (22) |
| **Hard Quant Math & Abstention** | 100.0% (8) | 87.5% (8) | 37.5% (8) |
| **Retirement, Healthcare & 2026 Law** | 100.0% (13) | 84.6% (13) | 46.1% (13) |
| **Global Expat & Cross-Border** | 100.0% (29) | 75.9% (29) | 27.6% (29) |
| **UHNW Estate, Trusts & Philanthropy** | 100.0% (24) | 79.2% (24) | 25.0% (24) |
