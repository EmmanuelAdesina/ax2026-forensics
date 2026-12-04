# Report 10 — Final Decision

**Subject:** Polymarket wallet `ax2026` (`0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0`)
**Question:** Is the wallet's strategy replicable starting with **$20**?
**Decision:** **NOT REPLICABLE with $20.**

A separate, capacity-feasible strategy — copying the same signals at the 5-share minimum with **≥$500** of capital — is **conditionally viable** and is specified below. It is **not** a replication of the wallet's economics, and it does not change the $20 verdict.

---

## 10.1 The decision rule

The verdict was fixed before the final simulation run:

| Condition | Result | Pass? |
|---|---|---|
| Can a $20 account place the wallet's positions at proportional size? | 1 of 2,930 signals clears the 5-share minimum; median scaled target is 0.81% of the minimum | **No** |
| If it copies at the minimum instead, does it take enough signals to track the strategy? | 703 of 2,713 pre-game lots (25.9%); 344 of 2,266 ≤$50 lots (15.2%) | **No** |
| Does the feasible $20 path survive ordinary drawdown? | Falls to **$0.99** (−95.2%) on the historical path; two of four walk-forward starts end below $1 | **No** |
| Is the result robust to execution? | A **0.5¢** price difference flips the ≤$50 outcome from **+634.7%** to **−97.9%** | **No** |
| Is the positive segment statistically distinguishable from zero? | ≤$10: CI **−8.5% to +24.7%** (includes zero); ≤$50: CI **+2.2% to +26.3%** but 95.2% drawdown | **Only at ≤$50, and not survivable at $20** |
| Is the wallet's dollar PnL a scalable per-dollar edge? | 93.7% of token PnL from 10 tokens; pre-deposit $5k-scale return **+4.4%** | **No** |

**A single “No” on the first three conditions is sufficient for NOT REPLICABLE. All three fail.**

## 10.2 Evidence summary

| Report | Finding | Weight in the verdict |
|---|---|---|
| 1 — Identity | `0xaa6c…abe2d0` is the official `ax2026` wallet; 4,241 activity rows, 2,930 fills, SHA-256 provenance | Establishes the subject is real |
| 2 — Financial reconstruction | $404,815.93 deposited, $1.71M bought, $2.22M redeemed, **$511,828** net; official position PnL within **$9.69** | The profit is real and correctly measured |
| 3 — Execution | 100% BUY, 100% hold-to-resolution, 2,928/2,930 taker fees, on-chain taker confirmation | The strategy is a directional hold, not market-making |
| 4 — Strategy | 92.6% pre-game, median 226 min before start, sports probability forecasting, size concentrated after the $400k deposit | The signal is observable and pre-game |
| 5 — Edge | Dollar-weighted edge **+17.4 points** (CI +4.1 to +26.3), but 93.7% of PnL from 10 tokens; pre-deposit return +4.4% | There is an edge, but it is thin and concentrated |
| 6 — $20 study | Exact scaling 1/2,930; min-ticket 703 bets, $388.87 in-sample, **95.2% drawdown to $0.99**, 0.5¢ flips to ruin | The $20 path fails |
| 7 — Minimum capital | Full executable coverage needs **≈$500**; $20 is 25× below it | The binding constraint is capital, not signal access |
| 8 — Risk | Near-ruin, concentration, survivorship, execution chaos, platform risk | The failure modes are structural |
| 9 — Reproducibility | Deterministic pipeline, fixed seeds, hashes, reconciliation checklist | The result is auditable |

## 10.3 Why $20 fails

### 1. The wallet's position sizes are not scalable to $20

The wallet's equity at trade ranges from ~$5,000 pre-deposit to ~$900,000 post-deposit. Scaling a $103,104.76 ticket by `20 / 900,000` gives **$2.29**, which is less than one 5-share ticket at $0.37 ($1.85). Across all 2,930 fills:

- **1** signal clears the 5-share minimum (0.03%);
- median scaled target is **0.81%** of the minimum;
- the 90th percentile is **1.6%** of the minimum;
- the maximum is **2.23×** the minimum, from the single $103k NFL ticket.

“Copy the wallet with $20” is therefore not a smaller version of the wallet. It is a different strategy that can only buy the minimum.

### 2. Minimum-ticket copying is capital-starved

At $20, the min-ticket copier executes **703 of 2,713 pre-game signals (25.9%)**, or **344 of the 2,266 ≤$50 lots (15.2%)**. Which signals it takes is determined by whether cash happens to be free, not by edge. That is a path-selected sample, not the strategy.

### 3. The feasible path is near-ruin

| Strategy | Bets | Final equity | ROI | Max drawdown |
|---|---:|---:|---:|---:|
| Min-ticket, all pre-game | 703 | $388.87 | +1,844.3% | **95.2%** |
| Min-ticket, ≤$50 | 344 | $146.94 | +634.7% | **95.2%** |
| Fixed $5, all signals | 6 | $0.01 | −100% | 100% |
| Conviction filter (in-sample) | 46 | $36.81 | +84.0% | 57.3% |

The ≤$50 path fell from $20.00 to **$0.99** on 2026-11-05 before recovering to $146.94. An operator would have to keep betting after losing 95% of the bankroll. That is a behavioral precondition, not a strategy property.

### 4. The result is chaotic with respect to execution

| Slippage | Bets | Final equity | ROI |
|---:|---:|---:|---:|
| 0.0¢ | 344 | $146.94 | +634.7% |
| 0.5¢ | 10 | **$0.42** | **−97.9%** |
| 1.0¢ | 33 | **$0.52** | **−97.4%** |
| 2.0¢ | 341 | $135.54 | +577.7% |
| 3.0¢ | 13 | **$0.33** | **−98.3%** |
| 5.0¢ | 269 | $90.02 | +350.1% |

The non-monotonicity is the finding: a half-cent difference changes which 5-share tickets are affordable, which changes the early win/loss sequence, which changes the entire path. A retail copier cannot control fills to that precision.

### 5. The wallet's own small-capital phase does not support a $20 thesis

Before the $400k deposit, the wallet ran **$5,000** and 2,138 tickets for a net **+$425.65 (+4.4%)**. That is 250× the $20 bankroll and produced about **$0.20 per ticket**. The large-ticket phase that made $511k required **$400,000** and 15 days. There is no $20 configuration that reproduces either phase.

## 10.4 What is replicable

The **signal** is replicable: the wallet's fills are public, timestamped, and 92.6% pre-game. The **economics** are not. Specifically:

- A copier can observe the wallet's entries and buy the same outcome tokens.
- A copier cannot observe the wallet's **model**, only its bets.
- A copier cannot place the wallet's **size** at $20.
- A copier cannot avoid **latency and adverse selection**; the historical fill price is not a guaranteed copy price.

The honest description is: *“a public-signal copier that samples a large-ticket bettor's pre-game sports picks at the minimum ticket size.”* It is not the same strategy, and its in-sample returns are not a forecast of the wallet's.

## 10.5 The conditional $500+ path

This is the only configuration in the study that is both fully executable and survivable in-sample. It is **separate** from the $20 question.

| Parameter | Specification |
|---|---|
| Capital | **$500** minimum; $1,000–$2,500 prudent |
| Universe | Pre-game only; all categories; wallet ticket ≤$50 |
| Entry | 5-share minimum at the first observable price within 60s of the wallet fill; skip if price moved >2¢ |
| Exit | Hold to resolution; redeem within 24h of settlement |
| Position cap | ≤5% of bankroll per bet; ≤20 concurrent positions |
| Fee model | `0.05·p·(1−p)·shares` (0.03 on some markets) |
| Expected in-sample result | 2,696 bets, $1,450.68, **+190.1%**, max drawdown **10.6%** |
| Coverage | 99.4% of pre-game lots (100% of executable) |
| Key risk | Survivorship and edge decay; the 36-day sample is short |

At $500 the same signal stream is **not** a $20 strategy scaled up: it takes 3.8× more signals, diversifies across ~20 concurrent positions, and cuts the drawdown from 95.2% to 10.6%. The absolute in-sample profit is **$950.68** over 36 days. That is a plausible research path, not a proven income stream.

**Why not call this “replicable”?** Because it has not been forward-tested, it depends on the wallet continuing to trade, and its in-sample edge is estimated from a leaderboard-selected wallet. The correct label is **conditionally viable, pending shadow validation**.

## 10.6 Pre-registered shadow validation

Before collecting any forward data, the following protocol is fixed. It is designed to falsify the $500 path, not to confirm it.

| Item | Rule |
|---|---|
| Duration | **30 consecutive days** |
| Minimum sample | **100 resolved bets** |
| Capital | **$500** |
| Universe | Pre-game only; all categories; wallet ticket ≤$50 |
| Entry | 5-share minimum; first observable price within 60s; skip if moved >2¢ |
| Exit | Hold to resolution; redeem within 24h |
| Logging | Every signal, quote, fill, fee, and settlement timestamp |
| Primary metric | Per-bet ROI with event-cluster bootstrap 95% CI |
| Secondary metrics | Max drawdown, win rate, average slippage, fee reconciliation |

**Pass criteria (all must hold):**

1. ≥100 resolved bets.
2. Per-bet ROI 95% CI **lower bound > 0**.
3. Max drawdown **< 25%**.
4. No single bet **> 5%** of bankroll.
5. Observed fees and slippage reconcile with the model within **5%**.

**Fail criteria (any one closes the path):**

1. Per-bet ROI point estimate **≤ 0** after 100 bets.
2. Max drawdown **≥ 40%**.
3. Median observed slippage **> 2¢**.
4. The wallet stops trading for **7 consecutive days**.

**Decision rule:** PASS promotes to a second 30-day stage at the same size. FAIL closes the path. No discretionary override, no re-running the window until it passes, no post-hoc filter changes.

## 10.7 What would change the verdict

The $20 verdict would change only if one of these were demonstrated:

1. **Fractional-share execution at $20.** Polymarket's minimum is 5 shares; if a venue allowed fractional shares with the same fees, exact scaling would become feasible. No such venue is in scope.
2. **A forward $20 sample with a positive lower confidence bound and drawdown <25%.** The current path has a 95.2% drawdown and two of four walk-forward starts below $1; a forward sample would have to contradict that.
3. **Evidence that the wallet's signals are copyable with <0.5¢ slippage and stable affordability.** The slippage grid shows the opposite: sub-cent changes flip the path.
4. **A different capital rule that lets $20 take all signals.** There is none at the 5-share minimum.

The verdict would **not** change because of:

- a better in-sample filter (the conviction filter was beaten by random);
- a longer backtest on the same 36 days;
- the wallet's leaderboard rank or headline PnL;
- a single lucky $20 path.

## 10.8 What not to do

- **Do not treat the $388.87 or $146.94 in-sample terminals as expected returns.** They are one path each, with 95.2% drawdowns.
- **Do not copy the wallet's large tickets.** They require $100k+ and are 5,155× the $20 bankroll.
- **Do not use the leaderboard's $552,763 as the PnL target.** The official position PnL is $511,818.59; the leaderboard uses a different formula.
- **Do not use third-party position values.** PMWallets ($27.59) and Vike ($30,100) disagree with the official $1,621.72.
- **Do not describe the $500 path as “replicating ax2026.”** It copies the signal at minimum size; it does not reproduce the wallet's sizing or its dollar PnL.

## 10.9 Final answer

**NOT REPLICABLE with $20.**

The wallet is real, the profit is real, and the signal is public. But the strategy's dollar result is a **large-ticket, post-deposit, concentrated** phenomenon: 93.7% of token PnL comes from 10 tokens, the pre-deposit $5k phase made +4.4%, and the $511k was booked after a $400k deposit in 11 days. At $20, exact scaling clears the 5-share minimum on **1 of 2,930** signals; minimum-ticket copying takes **25.9%** of pre-game signals and falls to **$0.99** (−95.2%) before recovering. The feasible path is not robust to a **half-cent** of slippage.

A **$500+** minimum-ticket copier is conditionally viable in-sample (+190.1%, 10.6% max drawdown) and is worth a pre-registered 30-day shadow test. That is a different strategy, with different capital, different risk, and no forward evidence. It does not make the $20 case replicable.

**Recommendation:** do not deploy $20 to this strategy. If the signal is to be pursued, capitalize it at **$500–$2,500**, run the 30-day shadow protocol in §10.6, and treat failure as the default outcome until the forward data says otherwise.

**$50 follow-up:** Report 11 tests the obvious intermediate. $50 is materially better than $20 — 41.7% coverage, 51.4% max drawdown, and all four walk-forward starts positive — but it still fails the coverage and drawdown tests. It is a reasonable **shadow-test** bankroll, not a replication, and it does not move the $500 minimum.

**$100 follow-up:** Report 12 tests the next level. $100 reaches **80.0%** coverage and **39.8%** max drawdown, and all four walk-forward starts finish positive with 23–34% drawdowns. It is the first credible shadow-test size, but exact scaling still clears the minimum on only **0.96%** of fills, and it remains below the $500 full-coverage threshold.
