# Report 6 — The $20 Study

**Question:** Can a $20 account replicate the wallet's strategy?
**Answer:** **Mechanically yes, economically no.** Exact proportional scaling is infeasible (1 of 2,930 signals). Minimum-ticket copying is feasible but takes only ~26% of pre-game signals, suffers a **95.2% drawdown to $0.99**, and is so path-sensitive that a **0.5¢** price difference flips the ≤$50 outcome from **+634.7%** to **−97.9%**. The in-sample terminal values are real arithmetic, not a reliable strategy.

---

## 6.1 Experimental design

### Capital and constraints

| Parameter | Value | Source |
|---|---|---|
| Starting capital | **$20.00** | User brief |
| Minimum order | **5 shares** | Gamma `order_min_size` (all 2,930 lots) |
| Fee | `0.05 × shares × p × (1−p)` (0.03 on 76 lots, 0 on 3) | Gamma `fee_schedule`; validated on 2,927 fills |
| Tick size | 0.001 (2,897 lots), 0.01 (33) | Gamma `tick_size` |
| Resolution | Winning lots pay $1.00/share; losers $0.00 | On-chain redemptions |
| Copier redemption | Winners: `min(wallet redemption, scheduled start + 4h)`, floored at fill + 30 min. Losers: position last-event time. | Corrected model; the wallet batch-redeemed up to 18 days late |
| Entry price | Wallet's raw fill price + optional slippage | Optimistic for large tickets; reasonable for 5-share orders |
| Drawdown mark | Cash + open positions at **cost** until resolution | Conservative for unrealized gains; does not mark down open losers |
| Look-ahead | None: entries use only trade timestamp; outcomes use resolution | — |

The redemption rule is an approximation, not a claim of exact settlement. It prevents the copier from inheriting the wallet's **batched** redemption delay, which would lock capital for days after a market had resolved. The 4-hour cap is a sports-market assumption; a few games (extra innings, delays) may resolve later. The effect on the conclusion is small because losers return no cash and winners are capped, not extended.

### Three experiments

1. **Exact behavioral scaling.** Replicate the wallet's dollar ticket sizes scaled by `$20 / wallet_equity_at_trade`. This is the literal interpretation of “copy the wallet with $20.”
2. **Minimum-ticket copy.** Buy the 5-share minimum on every signal (or a filtered subset), hold to resolution, recycle capital. This is the feasible interpretation.
3. **Filtered/optimized copy.** Pre-game only, restricted leagues/price bands/conviction, fixed $5 tickets, a temporal out-of-sample window, and a random benchmark.

All experiments use the same 2,930-lot archive and the same fee/resolution model. The simulator is event-driven: buys and resolutions are processed in timestamp order, with resolutions before buys at the same second. Capital is fully funded; there is no leverage.

## 6.2 Experiment 1 — Exact proportional scaling

The wallet's equity at each trade ranges from ~$5,000 (pre-deposit) to ~$900,000 (post-deposit). Scaling a $103,105 ticket by `20 / 900,000` gives **$2.29**, which is **less than one 5-share ticket** at $0.37 ($1.85) — and most signals are far smaller.

| Metric | Result |
|---|---:|
| Lots with scaled target ≥ 5-share minimum | **1 / 2,930 (0.03%)** |
| Median scaled target / minimum ticket | **0.81%** |
| 90th percentile scaled target / minimum ticket | 1.6% |
| Max scaled target / minimum ticket | 2.23× |
| Executed bets | **1** |
| Final equity | **$26.89** (+34.4%) |
| Skipped for minimum size | 2,912 |
| Skipped for resolution timing | 17 |
| Max drawdown | 0.6% |

The one executable signal was the $103k NFL ticket, scaled to ~11.15 shares; it happened to win, producing a misleading +34.4%. The correct conclusion is **exact scaling is infeasible**: the minimum order size is larger than the scaled target for **99.97%** of the wallet's signals. A $20 account cannot replicate the wallet's position sizing; it can only buy the minimum.

## 6.3 Experiment 2 — Minimum-ticket copy

### All signals (pre-game + in-play)

| Metric | Value |
|---|---:|
| Executed bets | **786** |
| Wins / losses | 485 / 301 |
| Win rate | 61.7% |
| Final equity | **$416.77** |
| ROI | **+1,983.8%** |
| Max drawdown | **95.2%** |
| Skipped for capital | 2,127 |
| Skipped for minimum size | **0** |
| Skipped for resolution timing | 17 |
| Time locked | 94.1% |
| Average concurrent positions | 20.2 |
| Peak exposure | $123.15 |
| Per-bet ROI | +19.6% |

The earlier draft reported 33 “minimum size” skips. Those were a floating-point artifact — `(5 × p) / p` sometimes rounded to 4.999… and was treated as below the 5-share minimum. The simulator now sets the minimum order to exactly 5 shares; the skip count is zero. This correction changed the path, which is why the numbers in this report differ from the earlier draft.

### Pre-game only

| Metric | Value |
|---|---:|
| Executed bets | **703** |
| Final equity | **$388.87** |
| ROI | **+1,844.3%** |
| Max drawdown | **95.2%** |
| Skipped for capital | 1,993 |
| Per-bet ROI | +20.3% |
| Win rate | 62.2% |

### Filtered by wallet ticket size (pre-game)

| Wallet ticket cap | Bets | Final equity | ROI | Max DD | Skipped (capital) | Per-bet ROI | Win rate | Simulated-bet ROI 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ≤ $10 | 184 | **$59.18** | +195.9% | 95.2% | 1,921 | +8.5% | 54.3% | **−8.5% to +24.7%** |
| ≤ $50 | 344 | **$146.94** | +634.7% | 95.2% | 1,906 | +14.5% | 58.1% | **+2.2% to +26.3%** |
| ≤ $100 | 378 | $174.25 | +771.2% | 95.2% | 1,916 | +16.0% | 59.3% | — |
| ≤ $250 | 429 | $213.29 | +966.4% | 95.2% | 1,923 | +17.5% | 60.4% | +5.2% to +30.0% |
| ≤ $1,000 | 526 | $287.30 | +1,336.5% | 95.2% | 1,955 | +19.7% | 61.8% | — |
| All | 703 | $388.87 | +1,844.3% | 95.2% | 1,993 | +20.3% | 62.2% | +8.8% to +31.1% |

The **≤$10** segment — the only one where the wallet's own ticket is small enough that price impact is negligible — has a positive point estimate but a confidence interval that **includes zero**. The **≤$50** segment is statistically positive, but it is still a capital-constrained **15.2%** sample of the 2,266 ≤$50 lots (12.7% of all pre-game lots), and it carries the same 95.2% drawdown.

### The equity path (≤$50 strategy)

| Date | Equity | Note |
|---|---:|---|
| 2026-10-28 | $17.04 | First day |
| 2026-10-30 | $9.01 | Early losses |
| 2026-11-05 | **$0.99 (intraday)** | **Trough — 95.2% drawdown; daily close $5.41** |
| 2026-11-06 | $3.30 | Lottery-like recovery |
| 2026-11-09 | $22.74 | Back above start |
| 2026-11-13 | $35.24 | |
| 2026-11-18 | $54.68 | |
| 2026-11-23 | $61.71 | |
| 2026-11-29 | $142.86 | |
| 2026-12-03 | **$146.94** | Final |

The account fell to **99 cents** on Nov 5. A rational operator would have stopped, topped up, or written off the experiment. The recovery to $147 is a **survivorship path**, not a strategy property. This is the single most important result in the $20 study.

## 6.4 Experiment 3 — Filtered / optimized copy

| Strategy | Bets | Final equity | ROI | Max DD | Notes |
|---|---:|---:|---:|---:|---|
| Fixed $5, all signals | 6 | **$0.01** | −100.0% | 100% | Wiped in the first 6 bets |
| Fixed $5, pre-game, max 4 positions | 6 | **$0.01** | −100.0% | 100% | Same |
| Fixed $5, NFL/NHL/Soccer/CFB, max 4 | 8 | $0.00 | −100.0% | 100% | Same |
| Fixed $5, + price band 0.40–0.70 | 6 | $0.00 | −100.0% | 100% | Same |
| Conviction: pre-game, big leagues, p 0.40–0.70, wallet ≥$250, max 3 | 46 | **$36.81** | **+84.0%** | 57.3% | Survives, but see benchmark |
| Out-of-sample from 2026-11-23, fixed $5 | 6 | $0.00 | −100.0% | 100% | 6 bets is not a test |

The **conviction filter** is the only variant that makes money without near-ruin: 46 bets, +84.0%, 57.3% max drawdown. But it was chosen after looking at the data (in-sample optimization), and it is not better than random in the same period:

| Random benchmark (same late-period universe, $5 fixed, max 4) | Bets | Final equity | ROI | Max DD |
|---|---:|---:|---:|---:|
| Seed 0 | 19 | $24.69 | +23.5% | 30.5% |
| Seed 1 | 20 | $61.40 | +207.0% | 19.6% |
| Seed 2 | 17 | $50.10 | +150.5% | 37.1% |
| Seed 3 | 18 | $38.30 | +91.5% | 47.9% |
| Seed 4 | 19 | $54.07 | +170.4% | 18.7% |
| **Median** | **19** | **$50.10** | **+150.5%** | 30.5% |

The random subsets were drawn from the same pre-game, big-league, 0.40–0.70 price universe after 2026-11-23. Their median return (**+150.5%**) is **higher** than the conviction filter's +84.0%. The late-period universe was broadly favorable; the conviction filter is not evidence of a replicable selection skill. It is a hypothesis for shadow validation, not a proven strategy.

The fixed-$5 variants fail because $5 is **25% of a $20 bankroll**. A short losing streak is fatal. The minimum-ticket version survives longer only because each ticket is ~$2.50 (12.5% of bankroll), but it still hits 95.2% drawdown.

## 6.5 Monte Carlo distribution

Resampling the 786 resolved bets with replacement (20,000 paths), with stake = min(observed cost, cash):

| Horizon | Median terminal | P(loss) | P(<$1) | P(≥2×) |
|---|---:|---:|---:|---:|
| 30 bets | $32.59 | 14.5% | 1.2% | 30.2% |
| 60 bets | $42.31 | 10.1% | 2.2% | 55.1% |
| 120 bets | $55.92 | 8.7% | 2.3% | 66.7% |
| 300 bets | $63.16 | 8.5% | 2.2% | 68.6% |
| 786 bets | **$62.34** | **8.6%** | **2.5%** | 29.2% (≥$100) |

Full-horizon percentiles: **p5 $15.60**, median **$62.34**, **p95 $224.17**. Median max drawdown **31.3%**, p95 **78.7%**.

The Monte Carlo is more optimistic than the single historical path because it assumes **independent bets** and **no concurrency constraint**. The real path hit 95.2% drawdown, worse than the MC's 95th percentile (78.7%). The MC should be read as a lower bound on tail risk, not a reassurance.

## 6.6 Walk-forward

Fresh $20, min-ticket, pre-game only, starting at four dates:

| Start | Bets | Final equity | ROI | Max DD |
|---|---:|---:|---:|---:|
| 2026-11-17 | 551 | $347.63 | +1,638.1% | 56.1% |
| 2026-11-19 | 300 | $152.64 | +663.2% | 67.9% |
| 2026-11-21 | 36 | **$0.57** | **−97.2%** | 98.2% |
| 2026-11-24 | 34 | **$0.53** | **−97.4%** | 97.5% |

A three-day difference in start date flips the outcome from **+1,638%** to **−97.2%**; the Nov 24 start also ruins. **Two of four** walk-forward dates end below $1. This is not a stable strategy; it is a path-dependent sampler whose result is dominated by the first few bets.

## 6.7 Execution perturbation

Slippage applied to the ≤$50 pre-game strategy (single historical path, not an expected value):

| Slippage | Bets | Final equity | ROI | Max DD | Per-bet ROI |
|---:|---:|---:|---:|---:|---:|
| 0.0¢ | 344 | $146.94 | +634.7% | 95.2% | +14.5% |
| 0.5¢ | 10 | **$0.42** | **−97.9%** | 97.9% | −66.2% |
| 1.0¢ | 33 | **$0.52** | **−97.4%** | 97.4% | −23.1% |
| 2.0¢ | 341 | $135.54 | +577.7% | 85.6% | +12.7% |
| 3.0¢ | 13 | **$0.33** | **−98.3%** | 98.3% | −56.7% |
| 5.0¢ | 269 | $90.02 | +350.1% | 87.7% | +9.4% |

The non-monotonicity is the point: a **half-cent** price difference changes which 5-share tickets are affordable, which changes the early win/loss sequence, which changes the entire path. At $20, the strategy is **chaotic with respect to execution**. That is not a property a retail operator can control.

Two things are simultaneously true:

- **Per-bet edge decays with slippage**, as expected: +14.5% at 0¢ → +12.7% at 2¢ → +9.4% at 5¢.
- **Terminal wealth is not monotonic**, because affordability jumps change the bet sequence. The 5¢ path is positive; the 0.5¢ and 1¢ paths are ruinous.

Caveat: the simulator uses the wallet's historical fill price plus slippage. For a 5-share order, the true price impact is small, but the **path sensitivity** is real because the bankroll is so small. The result is a fragility finding, not a precise slippage curve.

## 6.8 Why the in-sample numbers look so good

The min-ticket strategy equal-weights every signal at 5 shares. The wallet's **unweighted** pre-game edge is +7.8 points, and its small-ticket lots earned +10–11% ROI. Compounding that over hundreds of bets produces large percentage returns, even from $20. This is arithmetically correct.

But three things break the replication:

1. **Capital scarcity.** At $20, you take 25.9% of pre-game signals (15.2% of the ≤$50 universe), not all of them. The subset is chosen by whichever signals arrive when cash is free — not by edge.
2. **Near-ruin.** The historical path falls to $0.99. The terminal value requires continuing to bet after a 95% loss.
3. **Path chaos.** A 0.5¢ price difference flips the outcome from +635% to −98%. The result is not robust to execution.

The in-sample numbers are **not fabricated**; they are what the archive says would have happened on one path. They are also **not a replicable strategy**, because the path is fragile and the sample is survivorship-selected.

## 6.9 What the $20 study does and does not prove

**Proves:**

- Exact proportional scaling is infeasible at $20 (1/2,930).
- Minimum-ticket copying is mechanically feasible.
- The feasible version is capital-starved and path-dependent.
- The ≤$10 segment's edge is not statistically distinguishable from zero at the simulated sample size.
- The ≤$50 segment's edge is statistically positive in-sample, but the path includes a 95.2% drawdown.
- The fixed-$5 variants are wiped out by ordinary losing streaks.
- A random late-period benchmark outperforms the “conviction” filter, so the filter is not validated.

**Does not prove:**

- That the wallet's future signals will have the same edge.
- That a copier can observe and fill at the wallet's price (latency/adverse selection are not modeled from order-book data).
- That the 95.2% drawdown path is the only possible path (the MC shows a wide distribution).
- That the conviction filter generalizes (46 bets, in-sample chosen, beaten by random).

## 6.10 Bottom line

At $20, the strategy is a **minimum-ticket sampler of a large-ticket bettor's signals**. It can produce impressive in-sample percentages, but it does so by taking a small, path-selected subset, surviving a 95.2% drawdown to $0.99, and depending on execution luck measured in cents. **It is not a replication of the wallet's economics, and it is not a viable $20 strategy.** Report 7 shows the capital required to make the same signal stream robust; Report 10 gives the verdict.
