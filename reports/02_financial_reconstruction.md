# Report 2 — Financial Reconstruction

**Snapshot:** 2026-12-03 23:52 UTC
**Method:** Independent cash ledger from 4,241 activity rows, reconciled to official user-stats, positions, and on-chain transfers.

---

## 2.1 Deposits

Seven deposits, all USDC, total **$404,815.93**:

| Timestamp (UTC) | Amount | Note |
|---|---:|---|
| 2026-10-28 12:30:22 | $5,000.00 | Initial bankroll |
| 2026-10-30 18:21:34 | $1.68 | Dust |
| 2026-11-19 13:17:32 | $1,000.00 | Pre-scaling top-up |
| 2026-11-19 13:17:56 | $998.54 | Pre-scaling top-up |
| 2026-11-19 13:54:20 | $134,000.00 | Scaling |
| 2026-11-19 14:18:59 | $135,000.00 | Scaling |
| 2026-11-19 14:30:32 | $128,815.71 | Scaling |
| **Total** | **$404,815.93** | |

**$399,814.25 (98.8%)** of the deposits arrived on **2026-11-19** within 73 minutes. The wallet's trading character changes at that timestamp (Report 4).

## 2.2 Cash identity

```
final cash = deposits + redemptions − purchases
$915,022.49 = $404,815.93 + $2,221,406.64 − $1,711,200.08
```

| Item | Amount |
|---|---:|
| Deposits | $404,815.93 |
| Purchases (all-in, including fees) | $1,711,200.08 |
| Redemptions | $2,221,406.64 |
| **Final cash** | **$915,022.49** |
| Active positions (current value) | $1,621.72 |
| **Final equity** | **$916,644.21** |
| **Net PnL (equity − deposits)** | **$511,828.28** |

The identity holds to the cent. There are **no withdrawals**, no transfers out, and no stablecoin conversions in the observed activity.

## 2.3 Fee and notional reconciliation

| Metric | Independent | Official | Difference |
|---|---:|---:|---:|
| All-in purchase notional | $1,711,200.08 | — | — |
| Gross notional `Σ size × price` | $1,670,521.98 | — | — |
| Implied fees (all-in − gross) | $40,678.10 | $40,389.27 | **+$288.83 (+0.71%)** |
| Redemptions | $2,221,406.64 | — | — |
| Position PnL | $511,828.28 | $511,818.59 | **+$9.69** |
| Realized market PnL (lot-level) | $517,320.44 | $517,972.76 | **−$652.32** |
| Economic PnL | — | $523,999.87 | — |

The **$9.69** position-PnL difference is immaterial and is explained by the active-position mark (the live `/v2/value` snapshot moves between requests) and sub-cent rounding. The **$652** realized difference is consistent with lot-level resolution-timing and redemption-batch effects; the cash identity is exact, so this is an attribution difference, not missing money.

## 2.4 Official vs reconstructed PnL — all variants

| Variant | Amount | What it measures |
|---|---:|---|
| Cash-basis net PnL | **$511,828.28** | Final equity − deposits (the economic result) |
| Official `position_pnl` | $511,818.59 | Realized + unrealized, platform methodology |
| Token-level net PnL | $510,206.56 | Σ(payout − all-in cost) across 2,114 tokens |
| Lot-level realized PnL | $517,320.44 | Σ(payout − cost) across 2,930 lots, resolved only |
| Official `realized_market_pnl` | $517,972.76 | Platform realized |
| Official `economic_pnl` | $523,999.87 | Includes taker rebate ($12,181.28) |
| Leaderboard all-time PnL | $552,762.86 | Platform leaderboard formula; $28,763 above economic |

The **$511,828** cash-basis figure is the one used for the strategy conclusion. It is the only figure that is both independently reconstructed and economically complete (it includes every deposit, purchase, redemption, and the live position mark).

## 2.5 The "$495,038 realised 30d" claim

The supplied figure **$495,038** is the wallet's **cumulative realized PnL at 2026-12-02 00:00 UTC**, not a 30-day window. The official daily PnL series records `realized_market_pnl = $495,017.66` at timestamp `1796169600` (2026-12-02 00:00 UTC); the ~$20 difference is snapshot timing and rounding. A true 30-day window ending 2026-12-02 would start 2026-11-02, exclude the first five days of trading, and would not equal $495k. The figure should be read as cumulative-to-date.

**Conclusion:** the "$495,038 realised 30d" label is a mislabel. It should be read as **cumulative realized PnL to ~2026-12-02**. This matters because the true 30-day figure would understate the early period and overstate the late-period concentration.

## 2.6 Where the money was made

Realized PnL by resolution date (lot-level, resolved lots):

| Date | Daily PnL | Cumulative |
|---|---:|---:|
| Through 2026-11-20 | — | +$14,585 |
| 2026-11-21 | +$96,710 | +$111,295 |
| 2026-11-26 | +$125,188 | +$202,688 |
| 2026-11-29 | +$98,539 | +$337,020 |
| 2026-12-01 | +$160,059 | +$501,973 |
| 2026-12-03 | — | +$517,320 |

**97.2% of the realized profit was booked on or after 2026-11-21**, i.e. after the $400k deposit and inside the 11 days to 2026-12-01. The wallet's pre-deposit trading contributed **+$426** on $9,580 of turnover.

*Note:* the daily attribution above is by **lot resolution timestamp**, which can differ by a day or two from the platform's settlement timestamp (the official daily series shows $108,932 realized at 2026-11-22 00:00, versus $111,295 in the lot-level table). The difference is timing, not missing money; the cash identity in §2.2 is exact.

## 2.7 Concentration

Token-level (2,114 tokens, $510,206.56 net):

| Cut | Net PnL | Share | Ex-cut remainder |
|---|---:|---:|---:|
| Top 1 | $166,838 | 32.7% | $343,369 |
| Top 5 | $332,144 | 65.1% | $178,062 |
| Top 10 | $478,220 | 93.7% | **+$31,987** |
| Top 20 | $635,804 | 124.6% | **−$125,597** |
| Top 50 | $895,861 | 175.6% | **−$385,654** |

Lot-level (2,930 lots, $517,320.44 realized):

| Cut | Net PnL | Share | Ex-cut remainder |
|---|---:|---:|---:|
| Top 1 | $167,047 | 32.3% | $350,273 |
| Top 5 | $330,153 | 63.8% | $187,167 |
| Top 10 | $423,347 | 81.8% | **+$93,974** |
| Top 20 | $557,150 | 107.7% | **−$39,830** |
| Top 50 | $779,193 | 150.6% | **−$261,872** |

Both views agree on the conclusion: **the wallet is not a broad, diversified winner. It is a concentrated large-ticket bettor whose top handful of positions paid for everything else.** The token-level top 10 is the cleaner economic grouping (all buys of the same outcome aggregated); the lot-level view is a robustness check.

## 2.8 The $90k open-exposure claim

The live `/v2/value` endpoint returns **$1,621.72** for current positions. There are **820 redeemable worthless tickets** (resolved losers) and roughly **17 active positions**. The claim of "$90k open exposure" is not supported by the live book. The difference is likely stale third-party data or a different definition (e.g., lifetime notional), not current risk.

## 2.9 Limitations

1. The leaderboard formula is opaque; its $28,763 gap to `economic_pnl` is unresolved.
2. Active-position marks move with the market; the $1,621.72 is a snapshot.
3. The realized lot-level figure depends on resolution timestamps; the cash identity does not.
4. Fee reconciliation is 99.3% complete; the $288.83 residual is consistent with rounding and fee-schedule transitions (0.05 vs 0.03).
5. No tax, gas, or off-platform transfer analysis is included.

## 2.10 Bottom line

The wallet made **$511,828** net on **$404,816** of deposits, and the independent ledger matches the official position PnL within **$9.69**. But **93.7%** of the token-level profit comes from the top 10 tokens, **97.2%** was booked on or after Nov 21, and the pre-deposit $5k-scale trading made **+4.4%**. The economics are those of a **large-ticket, concentrated, post-deposit sports bettor**, not a scalable small-capital strategy.
