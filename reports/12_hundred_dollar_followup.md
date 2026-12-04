# Report 12 — The $100 Follow-Up

**Question:** Does **$100** make the strategy replicable?
**Answer:** **Not as a replication — but $100 is the first level that looks like a strategy rather than a lottery ticket.** It executes **80.0%** of pre-game signals, all four walk-forward starts finish positive, and the Monte Carlo median max drawdown is **14.3%**. It still skips **20%** of signals, the full historical path draws down **39.8%**, exact scaling clears the 5-share minimum on only **28 of 2,930** signals (**0.96%**), and a 5¢ slippage stress leaves only **+5.0%**. The minimum viable capital remains **≈$500**.

---

## 12.1 The ladder, with $100 in context

| Starting capital | Bets executed | Coverage of 2,713 lots | Final equity | ROI | Max drawdown |
|---:|---:|---:|---:|---:|---:|
| $20 | 703 | 25.9% | $388.87 | +1,844.3% | 95.2% |
| $50 | 1,131 | 41.7% | $492.17 | +884.3% | 51.4% |
| **$100** | **2,170** | **80.0%** | **$926.36** | **+826.4%** | **39.8%** |
| $250 | 2,547 | 93.9% | $1,134.78 | +353.9% | 18.6% |
| $500 | 2,696 | 99.4% | $1,450.68 | +190.1% | 10.6% |

$100 is a step change, not a marginal improvement:

- **Coverage doubles** from $50's 41.7% to **80.0%**.
- **Drawdown falls** from 51.4% to **39.8%**.
- **All four walk-forward starts** finish positive with drawdowns of **23–34%**.
- The ≤$50 universe at $100: **1,792 bets, $700.98 (+601.0%), 38.2% max DD**, mean per-bet ROI **+14.5%**.

It is still **5× below** the $500 full-coverage threshold, and it still skips one in five pre-game signals.

## 12.2 Exact scaling is still not a replication

At $100, scale each wallet ticket by `100 / wallet_equity_at_trade`:

| Metric | $20 | $50 | **$100** |
|---|---:|---:|---:|
| Signals clearing the 5-share minimum | 1 / 2,930 (0.03%) | 11 / 2,930 (0.38%) | **28 / 2,930 (0.96%)** |
| Median scaled target / minimum ticket | 0.81% | 2.04% | **4.07%** |
| 90th percentile | 1.6% | 3.94% | **7.89%** |
| Maximum | 2.23× | 5.57× | **11.15×** |

The 28 executable signals produce **28 bets, 18 wins, $100 → $163.28 (+63.3%)**, with a 13.8% max drawdown. That is a better sample than the 11 bets at $50, but 28 bets is still far too few to establish a strategy. **99.04%** of the wallet's fills remain too large to scale to $100.

## 12.3 Walk-forward: $100 passes all four starts

Fresh $100, minimum ticket, pre-game only:

| Start | Bets | Final equity | ROI | Max drawdown |
|---|---:|---:|---:|---:|
| 2026-11-17 | 774 | $502.54 | +402.5% | 34.3% |
| 2026-11-19 | 604 | $470.06 | +370.1% | **23.4%** |
| 2026-11-21 | 529 | $418.79 | +318.8% | 29.2% |
| 2026-11-24 | 417 | $363.85 | +263.9% | 27.4% |

This is the first capital level where the **worst** start is still +263.9%, and three of four starts have drawdowns under 30%. The Nov 19 start (23.4%) is the first single walk-forward path to meet a 25% drawdown rule.

It is still a narrow sample: four start dates inside a 36-day regime, all after the wallet's large-ticket phase began. It is evidence of robustness, not proof of persistence.

## 12.4 Slippage: the edge survives, but 5¢ nearly erases it

$100, wallet ticket ≤$50, pre-game:

| Slippage | Bets | Final equity | ROI | Max drawdown |
|---:|---:|---:|---:|---:|
| 0.0¢ | 1,792 | $700.98 | +601.0% | 38.2% |
| 0.5¢ | 1,662 | $581.00 | +481.0% | 41.9% |
| 1.0¢ | 1,325 | $368.98 | +269.0% | 49.4% |
| 2.0¢ | 1,147 | $308.22 | +208.2% | 51.8% |
| 3.0¢ | 976 | $213.99 | +114.0% | 51.6% |
| 5.0¢ | 639 | $105.00 | **+5.0%** | 70.2% |

At $100, no slippage level ruins the account, and 0.5–3¢ still produces +114% to +481%. But the drawdown rises to **50%+** beyond 1¢, and **5¢ leaves only +5.0%** — the edge is essentially gone at that stress. A retail copier cannot assume the 0¢ column.

## 12.5 Monte Carlo at $100

Resampling the 2,170 resolved pre-game min-ticket bets (20,000 paths):

| Horizon | Median terminal | P(loss) | P(<$1) | P(≥2×) |
|---|---:|---:|---:|---:|
| 30 bets | $111.43 | 18.5% | 0.0% | 0.0% |
| 60 bets | $122.09 | 11.7% | 0.0% | 0.0% |
| 120 bets | $141.55 | 6.0% | 0.0% | 1.5% |
| 300 bets | $195.36 | 2.9% | 0.0% | 46.7% |
| 2,170 bets | **$287.95** | **2.4%** | **0.0%** | **68.8%** |

Full-horizon percentiles: **p5 $107.88**, median **$287.95**, **p95 $885.61**. Median max drawdown **14.3%**, p95 **28.7%**.

The $100 MC is the first one whose 95th-percentile drawdown (28.7%) is in the same range as a workable risk limit. The deterministic path's 39.8% drawdown is worse than the MC's p95, because the MC assumes independent bets and no concurrency constraint — but the gap is much smaller than at $20 or $50.

## 12.6 Why $100 still fails the replication test

| Criterion | $20 | $50 | **$100** | $500 |
|---|---:|---:|---:|---:|
| Exact scaling feasible? | 0.03% | 0.38% | **0.96%** | ~100% of executable |
| Signal coverage | 25.9% | 41.7% | **80.0%** | 99.4% |
| Max drawdown | 95.2% | 51.4% | **39.8%** | 10.6% |
| Walk-forward starts positive | 2 of 4 | 4 of 4 | **4 of 4** | 4 of 4 |
| 5¢ slippage result | ruin | +89.2% | **+5.0%** | — |
| Passes a 25% drawdown rule? | No | No | **No** (39.8%) | Yes |

$100 solves the **ruin** problem and most of the **coverage** problem. It does not solve the **replication** problem (0.96% of signals) or the **drawdown** problem (39.8% on the full path). It is a credible **shadow-test** size, not a deployment size.

## 12.7 What $100 is good for

- **A serious shadow test.** $100 is large enough to take 80% of signals, hold ~20 concurrent positions, and survive the historical path without ruin. It is the first bankroll where a 30-day forward test would produce a meaningful sample (hundreds of bets) rather than a handful.
- **A 30% kill switch.** The full-path drawdown is 39.8%, so a 30% stop would have triggered; a 40% stop would not. Pre-register the rule before starting.
- **Not a deployment size.** The first ladder level that passes a 25% drawdown rule is **$250** (18.6% DD, 93.9% coverage); the first that executes essentially all signals is **$500** (99.4%, 10.6%). $100 is 5× below that.

## 12.8 Bottom line

**$100 is the first capital level that looks like a strategy, but it is still NOT REPLICABLE as a replication of the wallet.** It takes 80.0% of pre-game signals, survives all four walk-forward starts, and has a 14.3% median Monte Carlo drawdown. But it skips 20% of signals, draws down 39.8% on the full path, clears the exact-scaling minimum on only 0.96% of fills, and its edge falls to +5.0% under a 5¢ slippage stress.

The minimum viable capital remains **≈$500**. $100 is a reasonable **shadow-test** bankroll; $250 is the first level that passes a 25% drawdown rule; $500 is the first that executes essentially the full signal stream.
