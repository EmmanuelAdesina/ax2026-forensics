# ax2026 Forensics

A read-only forensic reconstruction of Polymarket wallet **`ax2026`** (`0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0`) and a quantitative test of whether its strategy can be replicated with **$20**.

## Verdict

> **NOT REPLICABLE with $20.**
>
> A separate minimum-ticket copier becomes conditionally viable at **≥ $500**. That is a different strategy, not a replication of the wallet's large-ticket economics.

## Why

The wallet is real and so is the profit: **$404,815.93** deposited, **$1.71M** traded, **$511,828** net PnL (official position PnL within **$9.69**). But the economics do not scale down:

| Finding | Number |
|---|---:|
| Token-level PnL from the top 10 tokens | **93.7%** |
| Pre-deposit $5k-phase return | **+4.4%** |
| Exact $20 scaling that clears the 5-share minimum | **1 / 2,930** signals |
| Median scaled target vs. minimum ticket | **0.81%** |
| $20 min-ticket coverage of pre-game signals | **25.9%** |
| $20 historical max drawdown | **95.2%** (trough **$0.99**) |
| 0.5¢ slippage result (≤$50 universe) | **−97.9%** |
| Minimum capital for full executable coverage | **≈ $500** |
| $500 in-sample result | **+190.1%**, 10.6% max DD |

At $20 the strategy is a path-selected sampler of a large-ticket bettor's signals. It can produce impressive in-sample percentages, but only by taking a quarter of the signals, surviving a 95% drawdown, and depending on sub-cent execution luck.

At **$50** the picture improves materially — 41.7% coverage, 51.4% max drawdown, and all four walk-forward starts finish positive — but it still fails the coverage and drawdown tests. See [Report 11](reports/11_fifty_dollar_followup.md).

At **$100** coverage reaches **80.0%**, the full-path drawdown falls to **39.8%**, and all four walk-forward starts finish positive with 23–34% drawdowns. It is the first credible **shadow-test** size, but exact scaling still clears the 5-share minimum on only **0.96%** of fills. See [Report 12](reports/12_hundred_dollar_followup.md). The minimum viable capital remains **≈$500**.

## Reports

| # | Report | Finding |
|---|---|---|
| 1 | [Identity & Provenance](reports/01_identity_and_provenance.md) | Wallet identity, archive, SHA-256 provenance |
| 2 | [Financial Reconstruction](reports/02_financial_reconstruction.md) | Cash identity and official reconciliation |
| 3 | [Execution Forensics](reports/03_execution_forensics.md) | 100% BUY, hold-to-resolution, taker fees, on-chain confirmation |
| 4 | [Strategy Reconstruction](reports/04_strategy_reconstruction.md) | Pre-game sports probability forecasting, sizing regime |
| 5 | [Edge Attribution](reports/05_edge_attribution.md) | +17.4-point dollar edge, concentration, small-ticket analysis |
| 6 | [$20 Study](reports/06_twenty_dollar_study.md) | Three experiments, walk-forward, Monte Carlo, slippage |
| 7 | [Minimum Capital](reports/07_minimum_capital.md) | Capacity ladder; $500 minimum |
| 8 | [Risk Assessment](reports/08_risk_assessment.md) | Near-ruin, concentration, survivorship, execution chaos |
| 9 | [Reproducibility Package](reports/09_reproducibility_package.md) | Scripts, seeds, hashes, audit checklist |
| 10 | [Final Decision](reports/10_final_decision.md) | Verdict, conditional $500+ path, shadow-validation protocol |
| 11 | [$50 Follow-Up](reports/11_fifty_dollar_followup.md) | $50 improves survival but still fails coverage and drawdown |
| 12 | [$100 Follow-Up](reports/12_hundred_dollar_followup.md) | $100 is the first credible shadow-test size; still not a replication |

Start with [reports/00_README.md](reports/00_README.md) for the package index.

## Reproduce

```bash
python scripts/download.py          # archive Data API v2 (network)
python scripts/fetch_metadata.py    # archive Gamma metadata (network)
python scripts/build_lots.py
python scripts/classify.py
python scripts/ledger_v1.py
python scripts/final_numbers.py
python scripts/deep_sim.py
python scripts/impact_sim.py
python scripts/run_experiments.py
```

The analysis pipeline is Python 3.13, standard library only. Money uses `Decimal` at 40-digit precision; timestamps are UTC. The brief suggested Rust; no Rust toolchain or repository existed on the analysis machine, so Python was used and the deviation is documented in Report 9.

## Data snapshot

- **Cutoff:** 2026-12-03 23:52 UTC
- **Last activity:** 2026-12-03 23:50:45 UTC
- **Archive:** 4,241 activity rows, 2,930 fills, 1,277 closed positions, 837 open, 2,006 markets
- **Sources:** Polymarket Data API v2, Gamma API, Polygon JSON-RPC (`polygon.drpc.org`)

## Scope and disclaimer

This is a read-only research project. It contains no private keys, no order-submission code, and no financial advice. All wallet data is public on-chain/API data. Third-party trackers are used only as supplementary checks and are not relied on for any conclusion.

The $500+ path is **not** validated for live trading. It is a hypothesis with a pre-registered 30-day shadow test in Report 10.
