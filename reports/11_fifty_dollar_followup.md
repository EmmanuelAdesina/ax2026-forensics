# Report 11 — The $50 Follow-Up

**Question:** If $20 is not replicable, does **$50** work?
**Answer:** **Better, but still not replicable.** At $50 the strategy no longer ruins on the historical path or on any of the four walk-forward starts, and the drawdown roughly halves. But it still takes only **41.7%** of pre-game signals, suffers a **51.4%** max drawdown, and exact proportional scaling clears the 5-share minimum on **11 of 2,930** signals (**0.38%**). The minimum viable capital remains **≈$500**.

---

## 11.1 The capital ladder, with $50 in context

Deterministic replay of the pre-game minimum-ticket strategy:

| Starting capital | Bets executed | Coverage of 2,713 lots | Final equity | ROI | Max drawdown |
|---:|---:|---:|---:|---:|---:|
| $20 | 703 | 25.9% | $388.87 | +1,844.3% | 95.2% |
| **$50** | **1,131** | **41.7%** | **$492.17** | **+884.3%** | **51.4%** |
| $100 | 2,170 | 80.0% | $926.36 | +826.4% | 39.8% |
| $250 | 2,547 | 93.9% | $1,134.78 | +353.9% | 18.6% |
| $500 | 2,696 | 99.4% | $1,450.68 | +190.1% | 10.6% |

$50 is a genuine improvement over $20:

- **More signals:** 1,131 vs 703 (+61%).
- **Lower drawdown:** 51.4% vs 95.2%.
- **No near-ruin:** the historical path stays above zero, and all four walk-forward starts finish positive.

It is still **10× below** the first capital level that executes the full signal stream ($500), and it still skips **58.3%** of pre-game signals.

## 11.2 Exact scaling is still infeasible

At $50, scale each wallet ticket by `50 / wallet_equity_at_trade`:

| Metric | $20 | **$50** |
|---|---:|---:|
| Signals clearing the 5-share minimum | 1 / 2,930 (0.03%) | **11 / 2,930 (0.38%)** |
| Median scaled target / minimum ticket | 0.81% | **2.04%** |
| 90th percentile | 1.6% | **3.94%** |
| Maximum | 2.23× | **5.57×** |

The 11 executable signals produce a simulation of **11 bets, 7 wins, $50 → $73.32 (+46.6%)**, with a 21.9% max drawdown. That is a tiny, lucky sample — not a replication. The literal “copy the wallet's positions with $50” remains infeasible for **99.62%** of its fills.

## 11.3 Walk-forward: $50 survives all four starts

Fresh $50, minimum ticket, pre-game only:

| Start | Bets | Final equity | ROI | Max drawdown |
|---|---:|---:|---:|---:|
| 2026-11-17 | 636 | $394.36 | +688.7% | 36.1% |
| 2026-11-19 | 540 | $356.76 | +613.5% | 54.7% |
| 2026-11-21 | 504 | $347.25 | +594.5% | 54.8% |
| 2026-11-24 | 354 | $239.77 | +379.5% | 43.7% |

This is the strongest argument for $50 over $20: the two ruinous $20 starts (Nov 21 and Nov 24, both below $1) become **+594.5%** and **+379.5%** at $50. The extra capital lets the account take enough early bets to avoid the “one loss and you're done” trap.

But every start still has a **36–55% drawdown**, and the return range is wide ($240–$394). That is not a stable operating profile.

## 11.4 Slippage: no ruin, but still fragile

$50, wallet ticket ≤$50, pre-game:

| Slippage | Bets | Final equity | ROI | Max drawdown |
|---:|---:|---:|---:|---:|
| 0.0¢ | 1,033 | $354.06 | +608.1% | 43.4% |
| 0.5¢ | 537 | $214.36 | +328.7% | 55.4% |
| 1.0¢ | 612 | $207.90 | +315.8% | 50.7% |
| 2.0¢ | 513 | $155.63 | +211.3% | 56.7% |
| 3.0¢ | 507 | $155.70 | +211.4% | 54.5% |
| 5.0¢ | 313 | $94.58 | +89.2% | **86.6%** |

Unlike $20, **no slippage level causes ruin**. That is a material improvement. But the drawdown stays above 50% for 0.5–3¢ and reaches 86.6% at 5¢, and the bet count still jumps around because affordability changes. $50 is less chaotic than $20, not robust.

## 11.5 Monte Carlo at $50

Resampling the 1,131 resolved pre-game min-ticket bets (20,000 paths):

| Horizon | Median terminal | P(loss) | P(<$1) | P(≥2×) |
|---|---:|---:|---:|---:|
| 30 bets | $61.13 | 18.9% | 0.0% | 0.0% |
| 60 bets | $70.99 | 12.8% | 0.0% | 6.3% |
| 120 bets | $89.69 | 6.6% | 0.0% | 36.5% |
| 300 bets | $128.60 | 4.4% | 0.1% | 66.4% |
| 1,131 bets | **$148.65** | **4.2%** | **0.1%** | **69.5%** |

Full-horizon percentiles: **p5 $50.90**, median **$148.65**, **p95 $463.28**. Median max drawdown **21.8%**, p95 **48.0%**.

The $50 MC is much healthier than the $20 MC (median $62.34, P(<$1) 2.5%, median MDD 31.3%). But the deterministic path's **51.4%** drawdown is worse than the MC's 95th percentile (48.0%), because the MC assumes independent bets and no concurrency constraint. The real path is still fatter-tailed than the model.

## 11.6 Why $50 still fails the replication test

| Criterion | $20 | **$50** | $500 |
|---|---:|---:|---:|
| Exact scaling feasible? | 0.03% | **0.38%** | ~100% of executable |
| Signal coverage | 25.9% | **41.7%** | 99.4% |
| Max drawdown | 95.2% | **51.4%** | 10.6% |
| Survives all walk-forward starts? | No (2 of 4 ruin) | **Yes** | Yes |
| Robust to 0.5¢ slippage? | No (ruin) | **Positive, 55.4% MDD** | — |
| Passes a 25% drawdown rule? | No | **No** | Yes |

$50 fixes the **ruin** problem but not the **coverage** or **drawdown** problem. It is an intermediate research size, not a replication and not a deployment size.

## 11.7 What $50 is good for

- **A forward-test size.** $50 is large enough to place 5-share tickets across ~20 concurrent positions and small enough to lose without material harm. If you want to validate the signal with real fills, $50 is a defensible *research* bankroll.
- **A kill-switch test.** The historical path's 51.4% drawdown would have tripped a 40% kill switch. A forward test at $50 should pre-register a **40% max-drawdown stop** and a **100-bet minimum** before judging the edge.
- **Not a deployment size.** The first level that passes both coverage and drawdown is **$500**; the prudent range is **$1,000–$2,500**.

## 11.8 Bottom line

**$50 is materially better than $20, but it is still NOT REPLICABLE as a replication of the wallet.** It takes 41.7% of pre-game signals, draws down 51.4%, and exact scaling still clears the minimum on only 0.38% of fills. The improvement is real: $50 survives all four walk-forward starts and no longer ruins on sub-cent slippage. That makes it a reasonable **shadow-test bankroll**, not a strategy that reproduces the wallet's economics.

The minimum viable capital remains **≈$500**; the $50 result does not move that threshold. The **$100** extension is in Report 12: it reaches 80.0% coverage and 39.8% max drawdown, and is the first credible shadow-test size.
