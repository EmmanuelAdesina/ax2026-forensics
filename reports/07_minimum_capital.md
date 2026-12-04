# Report 7 — Minimum Capital

**Question:** What capital is required to execute the strategy as observed, and what does that imply for $20?
**Answer:** Full **executable** minimum-ticket coverage needs **≈$500**. That is 25× the $20 brief and covers **99.4% of all pre-game lots** (100% of the 2,696 lots that are executable; 17 resolve at or before the fill timestamp). Replicating the wallet's actual dollar tickets needs **$100k+** for the top tickets and **~$400k** for the deposit regime.

---

## 7.1 Capacity ladder

Deterministic replay of the pre-game minimum-ticket strategy at increasing starting capital (same 2,713 pre-game lots, same fee/resolution model):

| Starting capital | Bets executed | Coverage of 2,713 lots | Final equity | ROI | Max drawdown |
|---:|---:|---:|---:|---:|---:|
| **$20** | 703 | **25.9%** | $388.87 | +1,844.3% | **95.2%** |
| $50 | 1,131 | 41.7% | $492.17 | +884.3% | 51.4% |
| $100 | 2,170 | 80.0% | $926.36 | +826.4% | 39.8% |
| $250 | 2,547 | 93.9% | $1,134.78 | +353.9% | 18.6% |
| **$500** | **2,696** | **99.4%** | **$1,450.68** | **+190.1%** | **10.6%** |
| $1,000 | 2,696 | 99.4% | $1,950.68 | +95.1% | 5.7% |
| $2,500 | 2,696 | 99.4% | $3,450.68 | +38.0% | 2.4% |
| $5,000 | 2,696 | 99.4% | $5,950.68 | +19.0% | 1.2% |
| $10,000 | 2,696 | 99.4% | $10,950.68 | +9.5% | 0.6% |
| $25,000 | 2,696 | 99.4% | $25,950.68 | +3.8% | 0.2% |

The remaining **17 lots** are not executable: their resolution timestamp is at or before the fill timestamp (late Dec 3 entries in markets that were already resolving). At $500 there are **zero capital skips**. “100% coverage” in this report means **100% of executable signals**, or 99.4% of all pre-game lots. The $50 row is examined separately in Report 11.

**The capacity curve is steep at the bottom.** At $20 you take 25.9% of signals; at $100 you take 80.0%; at $500 you take 99.4%. The drawdown falls from 95.2% to 10.6% over the same range. The binding constraint is **concurrency**, not total turnover: with ~20 positions open at ~$2.50 each, you need ~$50 of working capital, plus a buffer for losing streaks. $500 provides that buffer; $20 does not.

The ROI falls as capital rises because the fixed dollar profit is spread over a larger base. The absolute profit at $500 is **$950.68** over 36 days; at $20 it is **$368.87** on a much smaller base. The $500 version is the first one that is both **fully executable** and **survivable** (10.6% max drawdown).

## 7.2 Minimum capital for the wallet's actual tickets

| Ticket | Amount | Capital needed to place it |
|---|---:|---:|
| Pre-deposit median | $4.52 | $5 |
| Pre-deposit p99 | $21.21 | $22 |
| Post-deposit median | $244.20 | $245 |
| Post-deposit p90 | $5,654.94 | $5,655 |
| Post-deposit p99 | $25,729.25 | $25,730 |
| Largest ticket | **$103,104.76** | **$103,105** |
| Total deposits | $404,815.93 | $404,816 |

The wallet itself needed **$5,000** to run the small-ticket phase and **$400,000** to run the large-ticket phase. The $103k ticket alone is **5,155×** the $20 bankroll. Even the **median** post-deposit ticket ($244) is 12× the $20 bankroll, and the **p90** ($5,655) is 283×.

## 7.3 Why $500 is the minimum, not $2,500

An earlier draft used a $2,500 threshold because winning positions were held until the wallet's **batched redemption**, which could be 18 days after resolution. That locked capital and inflated the apparent requirement. The corrected model redeems at **market resolution (capped at scheduled start + 4h)**, which is what a copier would do. Under the corrected model:

- $500 executes **2,696 of 2,713** pre-game lots, with **zero capital skips**.
- $250 executes **93.9%** with an **18.6%** max drawdown.
- $100 executes **80.0%** with a **39.8%** max drawdown.
- $20 executes **25.9%** with a **95.2%** max drawdown.

The $500 threshold is therefore the **minimum for full executable coverage**, not a comfortable operating level. A prudent operator would use **$1,000–$2,500** to keep the drawdown under 6% and absorb settlement delays.

## 7.4 The wallet's capital history

| Date | Event | Capital |
|---|---|---:|
| 2026-10-28 | Initial deposit | $5,000.00 |
| 2026-11-18 | Pre-scaling equity (cash + open cost) | ~$7,851 |
| 2026-11-19 | $399,814.25 deposited in 73 minutes | ~$407,665 |
| 2026-12-03 | Final equity | **$916,644.21** |

The wallet did not start with $400k. It started with **$5,000**, ran a small-ticket book for three weeks, and made **+$426 on $9,580 of turnover (+4.4%)**. The $400k deposit was a **capital allocation decision**, not trading profit. The large-ticket strategy was only possible after that deposit.

This is the strongest evidence against a $20 replication: the wallet's own $5k-scale phase — 250× the $20 bankroll — produced **$426**, or **$0.09 per ticket**. A $20 account is 250× smaller than that phase and cannot even take all of its signals.

## 7.5 Return on capital

| Base | Net PnL | Return | Period |
|---|---:|---:|---|
| Total deposits | $511,828 | **+126.4%** | 36 days |
| Pre-deposit $5k phase | $426 | +8.5% on $5k | 21 days |
| Post-deposit capital (~$407.7k) | $511,402 | +125.4% | 15 days |
| $500 min-ticket strategy | $950.68 | +190.1% | 36 days (in-sample) |
| $20 min-ticket strategy | $368.87 | +1,844.3% | 36 days (in-sample, 95.2% DD) |

The percentage returns are highest at the smallest capital because the fixed per-ticket edge is spread over a tiny base. But the **absolute** returns are highest at the largest capital. A $20 account can post a large percentage and still end with **$59–$417**; a $500 account ends with **$1,451**; the wallet ends with **$916,644**.

## 7.6 Capacity conclusion

- **$20:** 25.9% coverage, 95.2% drawdown, near-ruin. Not viable.
- **$100:** 80.0% coverage, 39.8% drawdown. Still fragile.
- **$250:** 93.9% coverage, 18.6% drawdown. Borderline.
- **$500:** 99.4% coverage (100% of executable), 10.6% drawdown. Minimum viable for the min-ticket strategy.
- **$1,000–$2,500:** 100% of executable, 2.4–5.7% drawdown. Prudent operating range.
- **$100k+:** required to place the wallet's largest tickets; **$400k** for the full deposit regime.

The $20 brief is **25× below the minimum viable capital** for the only strategy a $20 account can execute. That is the quantitative core of the NOT REPLICABLE verdict.

## 7.7 Limitations

1. The capacity ladder is a single historical path; different start dates produce different coverage and drawdown (Report 6.6).
2. The model assumes all signals are observable and fillable at the wallet's price; latency and adverse selection would raise the capital requirement, not lower it.
3. The 36-day sample is short; the edge may decay.
4. The $500 threshold is in-sample; a forward shadow test could raise or lower it.
5. The 17 “unexecutable” lots are a resolution-timestamp artifact; a live copier might see them as already-resolved markets and skip them, or as still-tradeable and take them. Either way, they are <1% of the book.

## 7.8 Bottom line

**Full executable minimum-ticket coverage requires ≈$500.** At $20, the strategy is capacity-constrained to a quarter of its signals and a 95.2% drawdown. The wallet's own small-capital phase needed **$5,000** and made **$426**; its large-ticket phase needed **$400,000**. There is no $20 configuration that reproduces either phase.
