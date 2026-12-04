# Report 1 — Identity & Provenance

**Subject:** `ax2026` — `0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0`
**Snapshot:** 2026-12-03 23:52 UTC
**Confidence in wallet↔username mapping:** High (official Data API leaderboard + user-stats endpoints agree)

---

## 1.1 Identity

| Field | Value | Source |
|---|---|---|
| Proxy wallet | `0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0` | Data API `/v2/activity`, `/v2/positions` |
| Username | `ax2026` | Data API leaderboard, activity `name` field |
| Pseudonym | `Helpful-Capital-Swell` | Activity rows |
| Profile image | empty | Activity rows |
| Bio | empty | Activity rows |
| Join date | 2026-10-06 (epoch `1791290043`) | Data API user stats |
| First observed trade | 2026-10-28 12:30 UTC | Activity archive |
| Last observed activity | 2026-12-03 23:50:45 UTC | Activity archive |
| All-time PnL (leaderboard) | **$552,762.855** | Data API leaderboard |
| All-time volume (leaderboard) | **$3,406,857.66** | Data API leaderboard |
| PnL rank | **33** | Data API leaderboard |

The wallet is an active Polymarket proxy wallet. The username `ax2026` is attached to the same address in the leaderboard response and in every activity row. No attempt was made to deanonymize the person behind the wallet, and no personal identity is asserted in this report.

## 1.2 Official statistics (timestamp `1796338738`, 2026-12-03)

These are the platform's own numbers, used as the reconciliation target — not as the independent ledger.

| Metric | Value |
|---|---:|
| `realized_market_pnl` | $517,972.760414 |
| `unrealized_pnl` | −$6,154.173923 |
| `position_pnl` | $511,818.586491 |
| `settled_pnl` | $530,154.040014 |
| `economic_pnl` | $523,999.866091 |
| `fees` | −$40,389.273540 |
| `taker_rebate` | $12,181.279600 |
| `volume_usdc` | $1,670,521.980274 |
| `trade_count` | 2,930 |
| `trades` | 2,005 |

The discrepancy between `position_pnl` ($511,818.59) and `economic_pnl` ($523,999.87) is **$12,181.28**, essentially the `taker_rebate` ($12,181.28). That is consistent with `economic_pnl` including the rebate while `position_pnl` does not. The leaderboard's $552,762.86 is a further $28,762.99 above `economic_pnl`; the platform does not publish the leaderboard formula, so this difference is recorded as **unresolved platform methodology**, not as trading profit. It does not affect the strategy conclusion, which uses the reconciled $511.8k position PnL.

## 1.3 Data sources

| Dataset | Endpoint / source | Rows / records | Notes |
|---|---|---:|---|
| Activity | `https://data-api.polymarket.com/v2/activity` | 4,241 | Cursor-paginated; TRADE, REDEEM, DEPOSIT |
| Fills | `/v2/trades` | 2,930 | All BUY; no SELL |
| Open positions | `/v2/positions?redeemable=false` | 837 | Includes worthless resolved tickets |
| Closed positions | `/v2/positions?redeemable=true` | 1,277 | Historical |
| Redeemable | `/v2/positions?redeemable=true` | 820 | 820 worthless losing tickets |
| User stats | `/v2/user-stats` | 1 | Official PnL/fee/volume |
| Value | `/v2/value` | 1 | Current positions value $1,621.72 |
| Leaderboard | `/v2/leaderboard` | 4 windows | all/day/week/month |
| Market metadata | Gamma `/markets?condition_ids=…` | 2,006 | Resumable batches of 20; `closed=false` and `closed=true` |
| On-chain receipts | `https://polygon.drpc.org` | 40 tx sample | Role verification |

The old unversioned Data API endpoints return HTTP 410; all requests use `/v2/`. Gamma requires `closed=true` for resolved markets; the fetcher requests both `closed=false` and `closed=true` for each batch and merges the results.

## 1.4 Archive integrity

- **4,241** activity rows archived; **0** duplicate rows by `(transaction_hash, token_id, timestamp, type, size)`.
- **2,930** fills; **2,930** are `BUY`; **0** `SELL`; **0** merges, splits, or conversions.
- **1,276** `REDEEM` events; **7** `DEPOSIT` events.
- **2,006** unique conditions; **2,114** unique outcome tokens.
- **2,006 / 2,006** market metadata records retrieved; **0** missing.
- Every raw response is stored under `raw/` with a SHA-256 content hash in `raw/manifest.jsonl` (246 entries). `hashes.txt` records the SHA-256 of every raw and normalized artifact.

The manifest records endpoint, cursor in/out, HTTP status, byte count, content hash, fetch timestamp, and ETag where present. This makes the dataset reproducible and tamper-evident.

## 1.5 Data-quality checks

| Check | Result |
|---|---|
| Duplicate activity rows | 0 |
| Fills with side ≠ BUY | 0 |
| Fills with missing token/condition | 0 |
| Markets without metadata | 0 |
| Lots resolving before entry | 0 |
| Positions with `current_size > 0` but resolved | 29 active lots (expected) |
| Timestamps monotonic after sort | Yes |
| Negative cash in reconstruction | No (minimum cash $0.02 during the $20 simulation only) |
| Fee formula residual | Median implied rate 0.0501; 99% within 0.049–0.051 |

## 1.6 Third-party cross-checks (supplementary only)

| Source | Claim | Assessment |
|---|---|---|
| PMWallets | $27.59 unrealized | Stale/inconsistent with the live book ($1,621.72 positions value) |
| Vike | $30,100 unrealized | Stale/inconsistent; not used in the ledger |
| Leaderboard | $552,762.86 all-time PnL | Official, but methodology differs from `position_pnl` by $40,944; recorded, not used as the PnL target |

The independent ledger does **not** rely on third-party labels for maker/taker, PnL, or strategy. Those labels are used only as sanity checks, and their inconsistencies are documented rather than smoothed over.

## 1.7 Limitations

1. The leaderboard's all-time PnL cannot be fully decomposed from public endpoints; the $28,763 gap to `economic_pnl` is unresolved.
2. Activity timestamps are second-granularity and may lag on-chain inclusion.
3. The archive is a snapshot; late-arriving corrections after 2026-12-03 23:52 UTC are not captured.
4. No personal identity, location, or funding-source attribution is made.
5. The on-chain role sample covers 40 transactions, not all 2,930 fills; the full-sample fee incidence (2,928/2,930) is the stronger evidence.

## 1.8 Bottom line

The wallet is correctly identified, the archive is complete for the observed period, and the official statistics reconcile to the independent ledger within **$9.69** on position PnL. Identity is not a source of uncertainty in this investigation. The uncertainty is in **strategy replicability**, which Reports 4–10 address.
