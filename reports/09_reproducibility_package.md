# Report 9 — Reproducibility Package

**Question:** Can an independent reviewer reproduce every number in this package from the archived data?
**Answer:** Yes for the ledger, execution, strategy, edge, and simulation results. The pipeline is deterministic, file-based, and pure Python standard library. The only non-reproducible element is historical order-book depth, which Polymarket does not expose; latency and adverse selection are therefore bounded by scenario tests rather than measured.

---

## 9.1 Scope

This package contains:

- the raw API responses and a per-response manifest with SHA-256 hashes;
- normalized activity, trade, position, market, and lot-level ledgers;
- the analysis scripts that produce every table in Reports 1–8;
- the frozen parameter file (`config/investigation.json`);
- the run logs for each result set;
- this reproducibility report and the final decision memo.

It does **not** contain private keys, signed orders, API credentials, or any live-trading code. The investigation was read-only.

## 9.2 Environment and language deviation

| Item | Value |
|---|---|
| OS | Windows 11 (win32) |
| Python | **3.13.14** |
| Numerical libraries | none required by the pipeline; `pandas 3.0.5` and `numpy 2.5.2` are installed but unused |
| Arithmetic | `decimal.Decimal`, 40-digit precision for money; `float` only inside the Monte Carlo resampler |
| Timezone | UTC everywhere |
| Network | Polymarket Data API v2, Gamma API, Polygon JSON-RPC (`polygon.drpc.org`) |

**Documented deviation:** the brief suggested Rust. No Rust toolchain or Rust repository exists on this machine, and installing one would have added an unverifiable dependency to a read-only forensic task. The pipeline was implemented in Python 3.13 with the standard library only. This has **no effect on the economic result**: every transformation is deterministic, and the simulator is an event loop over the same archived lots.

## 9.3 Data sources and snapshot

| Source | Use | Endpoint / method |
|---|---|---|
| Polymarket Data API v2 | activity, fills, positions, PnL, value, volume, leaderboard | `https://data-api.polymarket.com/v2/...` |
| Polymarket Gamma API | market metadata, `game_start_time`, fees, tick size, `order_min_size` | `https://gamma-api.polymarket.com/markets` with repeated `condition_ids` |
| Polygon JSON-RPC | on-chain confirmation of maker/taker role and fee payment | `https://polygon.drpc.org` |
| PMWallets / Vike | supplementary position-value checks only | public pages; not used for PnL |

Snapshot: **2026-12-03 23:52 UTC**; last observed activity **2026-12-03 23:50:45 UTC** (`1796333194`). The Data API's unversioned endpoints return HTTP 410 and are not used.

Acquisition is resumable and logs every page:

```bash
python scripts/download.py          # raw pages + normalized core files
python scripts/fetch_metadata.py    # Gamma metadata for all 2,006 conditions
```

`raw/manifest.jsonl` has **246 entries** (29 paginated page files plus single-response endpoints), each with URL, query parameters, HTTP status, byte count, and content SHA-256. `raw/pages/` holds the verbatim page bodies.

## 9.4 Directory layout

```
ax2026-forensics/
  config/investigation.json     frozen wallet, snapshot, fees, thresholds, verdict rules
  raw/
    pages/                      verbatim API pages (29 files)
    manifest.jsonl              per-response provenance (246 entries)
    *.json                      consolidated raw pulls, simulation outputs
  normalized/
    activity_all.jsonl          4,241 activity rows
    trades_all.jsonl            2,930 fills
    positions_closed.jsonl      1,277 closed positions
    positions_open.jsonl        837 open positions
    positions_redeemable*.jsonl 820 redeemable positions
    markets.jsonl               2,006 Gamma market records
    lots.jsonl                  one row per buy lot
    lots_enriched.jsonl         lots + outcome, timing, category, fees (main dataset)
  scripts/                      analysis code (stdlib only)
  reports/                      Reports 1–10
  logs_*.txt                    run logs (UTF-16 on Windows)
  hashes.txt                    SHA-256 of raw/normalized artifacts
  hashes_scripts.txt            SHA-256 of scripts and reports
```

## 9.5 Pipeline

| Stage | Script | Input | Output | Report |
|---|---|---|---|---|
| Acquire | `download.py` | Data API | `raw/pages`, `normalized/*` | 1 |
| Metadata | `fetch_metadata.py` | Gamma API | `normalized/markets.jsonl` | 1, 3 |
| Build lots | `build_lots.py` | trades, positions, markets | `normalized/lots.jsonl` | 2–5 |
| Classify/enrich | `classify.py` | lots, markets | `normalized/lots_enriched.jsonl` | 4, 5 |
| Ledger | `ledger_v1.py`, `final_numbers.py` | activity, trades, positions | cash identity, deposits, ticket stats | 2 |
| Fees | `fee_check.py` | lots + Gamma fee schedule | fee-model validation | 3 |
| On-chain | `onchain_sample.py`, `inspect_tx.py` | Polygon RPC | maker/taker + fee transfer | 3 |
| Core stats | `analyze_core.py` | lots | win rate, hold time, concentration | 2, 4 |
| Timing/category | `timing_analysis.py`, `category_timing.py` | lots, markets | pre-game/in-play, category PnL | 4 |
| Calibration | `calibration.py` | lots, tokens | Brier scores | 5 |
| Edge | `edge_analysis.py`, `small_edge.py`, `token_pnl.py` | lots | edge, bootstrap CIs, concentration | 5 |
| Periods | `period_analysis.py`, `period_lots.py` | lots | pre/post-deposit split | 2, 5 |
| Wallet equity | `wallet_equity.py` | activity | equity path, drawdowns | 2, 7 |
| Simulator | `simulator.py` | `lots_enriched.jsonl` | event-driven $20 engine | 6, 7 |
| Distribution | `deep_sim.py` | simulator | Monte Carlo, ladder, walk-forward | 6, 7, 8 |
| Ticket filters | `impact_sim.py` | simulator | ≤$10/≤$50/… results | 6 |
| Sim bootstrap | `sim_bootstrap.py` | simulated bets | per-bet ROI CIs | 5, 6 |
| Equity path | `equity_path.py` | simulator | daily closes, trough | 6, 8 |
| Slippage | `slip_sim.py` | simulator | 0–5¢ sensitivity | 6, 8 |
| Experiments | `run_experiments.py` | simulator | fixed-$5, conviction, random benchmark | 6 |
| Scaling check | `check_scaling.py` | simulator | exact-scaling percentiles | 6 |

## 9.6 Run order

From the repository root, with the archive already present:

```bash
python scripts/build_lots.py
python scripts/classify.py
python scripts/ledger_v1.py
python scripts/final_numbers.py
python scripts/fee_check.py
python scripts/analyze_core.py
python scripts/timing_analysis.py
python scripts/category_timing.py
python scripts/calibration.py
python scripts/edge_analysis.py
python scripts/small_edge.py
python scripts/token_pnl.py
python scripts/period_analysis.py
python scripts/period_lots.py
python scripts/wallet_equity.py
python scripts/deep_sim.py
python scripts/impact_sim.py
python scripts/sim_bootstrap.py
python scripts/equity_path.py
python scripts/slip_sim.py
python scripts/run_experiments.py
python scripts/check_scaling.py
```

The scripts read only `normalized/` and write either stdout or `raw/*.json`. They do not call the network, with the exception of `download.py`, `fetch_metadata.py`, and `onchain_sample.py`, which are acquisition/verification steps and are not needed to reproduce the tables.

## 9.7 Determinism and seeds

| Source of randomness | Seed | Where |
|---|---:|---|
| Monte Carlo (20,000 paths) | **4242** | `deep_sim.py` |
| Simulated-bet cluster bootstrap | **1234** | `sim_bootstrap.py` |
| Random benchmark (5 draws) | **2026** | `run_experiments.py` |
| Edge bootstrap | fixed per script | `edge_analysis.py`, `small_edge.py`, `token_pnl.py` |

All seeds are fixed in code. Re-running the scripts on the same `lots_enriched.jsonl` reproduces the same tables. Floating-point Monte Carlo results may differ in the last digit across Python builds; the reported figures are rounded to cents or one decimal place.

## 9.8 Integrity and hashes

`hashes.txt` contains SHA-256 for the consolidated raw and normalized artifacts. Individual API page bodies are hashed separately in `raw/manifest.jsonl` (`content_sha256`). `hashes_scripts.txt` contains SHA-256 for every script, report, and the frozen config. To verify:

```powershell
Get-FileHash normalized\lots_enriched.jsonl -Algorithm SHA256
Get-Content hashes.txt | Select-String "lots_enriched"
```

Expected for the main dataset:

```
32d52a01a08be5ac17300d275122a5420334fa5c2f675d4c16d930fb4d42fa22  normalized\lots_enriched.jsonl
```

The lot-level dataset is the single source of truth for every strategy, edge, and simulation table. If its hash does not match, no downstream number should be trusted.

## 9.9 Auditor checklist

A reviewer can validate the package in this order:

1. **Row counts.** `activity_all.jsonl` = 4,241; `trades_all.jsonl` = 2,930; `lots_enriched.jsonl` = 2,930; unique outcome tokens = 2,114.
2. **Cash identity.** `deposits − buys + redemptions = final cash`; `final cash + active positions − deposits = net PnL`. Expected: `$404,815.93 − $1,711,200.08 + $2,221,406.64 = $915,022.49`; `$915,022.49 + $1,621.72 − $404,815.93 = $511,828.28`.
3. **Official reconciliation.** `position_pnl = $511,818.59`; delta `$9.69` (0.002%).
4. **Fee identity.** `usdc_size − size × price` should equal the taker fee for each fill; the aggregate implied fee is `$40,678.10` versus official `$40,389.27`.
5. **No sells.** `trades_all.jsonl` has 2,930 BUY and 0 SELL; realized PnL comes from 1,276 REDEEM events.
6. **Resolution.** Winning lots pay `$1/share`; losing lots pay `$0`; the 820 `REDEEMABLE_LOST` positions are worthless tickets, not open exposure.
7. **Simulator.** Re-run `deep_sim.py`; the ladder, MC, and walk-forward tables should match Report 6/7 to the reported precision.
8. **Verdict.** Apply the decision rule in Report 10 to the reproduced numbers; the verdict should be identical.

## 9.10 Known limitations and non-reproducible elements

1. **No historical order book.** Polymarket's public API exposes fills, not L2 snapshots. Latency and adverse selection cannot be measured; the simulator uses the wallet's fill price plus a fixed slippage grid. This is the largest unmodeled risk.
2. **Redemption timing is modeled.** The wallet batch-redeemed up to 18 days late. A copier is assumed to redeem at `min(wallet redemption, game_start + 4h)`, floored at fill + 30m. The cap is an assumption, not an observed settlement timestamp.
3. **Category classification is heuristic.** Slug prefixes and title keywords; “Other” is 24.6% of lots. Misclassification can move category PnL but not the total.
4. **Game start times are approximate for some non-sports markets.** A few `game_start_time` values may be market end times; the pre-game/in-play split is therefore accurate to a few percent, not to the second.
5. **Third-party data is stale.** PMWallets reported `$27.59` and Vike `$30,100` for current positions; the official `/v2/value` is `$1,621.72`. Third-party figures are not used for any conclusion.
6. **Survivorship is not fixable by reproduction.** The wallet was selected from a leaderboard because it is profitable. Reproducing the arithmetic does not remove selection bias.
7. **API drift.** Endpoints can change (the unversioned API already returns 410). The archived pages and hashes are the durable record; a future re-pull may not match.
8. **Short regime.** The large-ticket phase is 15 days old. The $20 and $500 simulations cover 36 days. Neither is a multi-regime test.

## 9.11 Correction log

The package was rebuilt after two modeling errors were found. Both are documented because they changed reported numbers:

| Version | Issue | Correction | Effect |
|---|---|---|---|
| v1 | Simulator charged the fee twice: `usdc_size` already includes the fee, but the engine applied `rate·p·(1−p)` again | Use raw `price` for the fill and apply the fee once | Raised per-bet ROI; changed all simulation tables |
| v1 | Minimum ticket computed as `(5·p)/p`, which sometimes rounded to `4.999…` and was skipped | Set `shares = 5.0` directly | 31 signals that were wrongly skipped became executable; path and terminal values changed |
| v1 | “Edge” subtracted a share-weighted price from an unweighted win rate | Report three coherent measures: unweighted +7.8, share-weighted +17.3, dollar-weighted +17.4 | Report 5 rewritten; downstream labels fixed |
| v1 | Winning lots redeemed at the wallet's batched redemption time | Cap at `game_start + 4h`, floor at fill + 30m | Capital unlocks earlier; minimum capital fell from ~$2,500 to ~$500 |

The current package is **v2**. All tables in Reports 2–8 use the corrected model. Where an older figure survives in prose, it is labeled as superseded.

## 9.12 Bottom line

The economic result is reproducible from `normalized/lots_enriched.jsonl` and the scripts in this package. The ledger reconciles to the official PnL within **$9.69**; the simulator is deterministic given its seeds; and every report cites the script that produced its tables. The verdict does not depend on the unavailable order-book data: it depends on the observed capital path, the minimum ticket size, and the concentration of the wallet's PnL, all of which are fully archived.
