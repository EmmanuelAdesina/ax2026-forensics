# ax2026 Forensic Investigation — Report Package

**Subject:** Polymarket wallet `0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0` (`ax2026`)
**Question:** Is the wallet's strategy replicable starting with **$20**?
**Verdict:** **NOT REPLICABLE with $20.** A related, distinct minimum-ticket strategy becomes conditionally viable at **≥ $500**; that is not a replication of the wallet and does not change the $20 verdict.
**Data snapshot:** 2026-12-03 23:52 UTC (last activity 2026-12-03 23:50:45 UTC)
**Investigation date:** 2026-12-04
**Mode:** Read-only. No private keys, no orders, no transfers.

---

## Reports

| # | Report | One-line finding |
|---|---|---|
| 1 | [Identity & Provenance](01_identity_and_provenance.md) | `0xaa6c…abe2d0` is the official `ax2026` wallet; 4,241 activity rows and 2,930 fills archived with SHA-256 provenance. |
| 2 | [Financial Reconstruction](02_financial_reconstruction.md) | $404,815.93 deposited, $1,711,200.08 bought, $2,221,406.64 redeemed, $915,022.49 cash + $1,621.72 positions = **$511,828 net PnL**, matching the official position PnL within $10. |
| 3 | [Execution Forensics](03_execution_forensics.md) | 100% BUY, 100% hold-to-resolution, 2,928/2,930 fills pay taker fees; on-chain decode confirms taker role. |
| 4 | [Strategy Reconstruction](04_strategy_reconstruction.md) | Pre-game sports probability forecasting, 92.6% of entries before game start, no exits, size concentrated after the $400k deposit. |
| 5 | [Edge Attribution](05_edge_attribution.md) | Genuine but heterogeneous forecasting edge (+17.4 points dollar-weighted, CI +4.1 to +26.3); 93.7% of token-level net PnL comes from the top 10 tokens, and ex-top-10 is only +$32k. |
| 6 | [$20 Study](06_twenty_dollar_study.md) | Exact proportional copy is infeasible (1/2,930 signals); minimum-ticket copy reaches $147–$417 in-sample but suffers a **95.2% drawdown to $0.99** and takes 15.2–25.9% of its universe. |
| 7 | [Minimum Capital](07_minimum_capital.md) | Full executable minimum-ticket coverage needs **≈$500**; $20 is 25× undercapitalized. |
| 8 | [Risk Assessment](08_risk_assessment.md) | Near-ruin path, concentration, survivorship, latency/adverse selection, and missing forward validation dominate the case. |
| 9 | [Reproducibility Package](09_reproducibility_package.md) | Scripts, hashes, run order, and known limitations; Python instead of Rust, documented as a deviation. |
| 10 | [Final Decision](10_final_decision.md) | **NOT REPLICABLE at $20**; conditional $500+ research path specified with pre-registered shadow criteria. |
| 11 | [$50 Follow-Up](11_fifty_dollar_followup.md) | **Still not replicable at $50**, but materially better: 41.7% coverage, 51.4% max DD, all four walk-forward starts positive. |
| 12 | [$100 Follow-Up](12_hundred_dollar_followup.md) | **First level that looks like a strategy**, but still not a replication: 80.0% coverage, 39.8% max DD, 0.96% exact-scaling feasibility. |

---

## The short version

The wallet is real and the profit is real. It deposited **$404,815.93**, turned over **$1.71M**, and ended with **$916,644** of equity — a **$511,828** net gain, or **+126% on deposits** in 36 days. The official position PnL is **$511,818.59**, so the independent ledger reconciles to within **$9.69**.

But the profit is not a $20 strategy:

- **93.7%** of token-level net PnL comes from the **top 10 tokens**. Remove them and the wallet made **+$31,987** on ~$1.6M of turnover.
- **81.8%** of realized lot-level PnL comes from the top 10 lots. Remove the top 20 and the wallet is **−$39,830**.
- Before the **$400k deposit on Nov 19**, the wallet's own $5k-scale trading made **+$426 on $9,580 turnover (+4.4%)** across 2,138 tickets. The small-ticket edge was real but dollar-small.
- The $517k was made after the deposit, in large tickets (median post-deposit ticket **$244**; p90 **$5,655**; max **$103,105**), concentrated in the 11 days from Nov 21 to Dec 1.
- A $20 account cannot place those tickets. The exact-scaling simulation could execute **1 of 2,930** signals.
- The minimum-ticket version at $20 takes **25.9%** of pre-game signals (15.2% of the ≤$50 universe), and its historical path fell to **$0.99** (a **95.2% drawdown**) before recovering. That is near-ruin, not a viable strategy.
- The only segment that is both executable at $20 and statistically positive — wallet tickets **≤$50** — still requires surviving that near-ruin; the truly low-impact **≤$10** segment's edge is **not** distinguishable from zero (bootstrap CI −8.5% to +24.7%).
- Full **executable** minimum-ticket coverage needs **≈$500**, 25× the stated bankroll. At $500 the same signal stream returns **+190.1%** in-sample with a **10.6%** max drawdown — a different, capacity-feasible strategy, not a $20 replication.

The correct conclusion is **NOT REPLICABLE with $20**. The conditional $500+ path is documented in Reports 7 and 10, with a 30-day shadow-validation protocol and pre-registered pass/fail thresholds.

---

## Package contents

```
reports/
  00_README.md                  this index
  01_identity_and_provenance.md
  02_financial_reconstruction.md
  03_execution_forensics.md
  04_strategy_reconstruction.md
  05_edge_attribution.md
  06_twenty_dollar_study.md
  07_minimum_capital.md
  08_risk_assessment.md
  09_reproducibility_package.md
  10_final_decision.md
  11_fifty_dollar_followup.md
  12_hundred_dollar_followup.md
scripts/                        all analysis code (stdlib + Decimal)
normalized/                     normalized ledgers (JSONL)
raw/                            raw API responses + manifest
config/investigation.json       frozen parameters (wallet, snapshot, fees, thresholds)
hashes.txt                      SHA-256 of consolidated raw/normalized artifacts
hashes_scripts.txt              SHA-256 of scripts and reports
logs_*.txt                      full run logs for every table in the reports
```

All monetary calculations use `Decimal` at 40-digit precision. All timestamps are UTC. No figure in this package is fabricated, interpolated, or rounded up to support a verdict. Where a number is an estimate, the report says so.
