# Report 8 — Risk Assessment

**Question:** What can go wrong, how likely is it, and how does it change the verdict?
**Answer:** The dominant risks are **near-ruin at $20** (95.2% drawdown, $0.99 trough), **concentration** (93.7% of profit from 10 tokens), **survivorship** (the wallet was selected ex post), and **execution path chaos** (0.5¢ flips +635% to −98%). These are not tail risks; they are the observed behavior of the strategy at the stated capital.

---

## 8.1 Risk matrix

| Risk | Likelihood at $20 | Impact | Evidence | Mitigation |
|---|---|---|---|---|
| Ruin / near-ruin | **High** | **Critical** | 95.2% drawdown to $0.99; 100% in fixed-$5 variants | ≥$500 capital; position caps; stop-loss at 50% |
| Path chaos / execution sensitivity | **High** | **Critical** | 0.5¢ slippage → −97.9%; 2¢ → +577.7% | Forward test; limit-order entries; larger capital |
| Concentration | **Certain** | **High** | Top 10 tokens = 93.7% of net PnL; ex-top-10 +$32k | Cap per event; diversify categories |
| Survivorship / selection | **Certain** | **High** | Wallet chosen from leaderboard; no forward test | Shadow validation; pre-registered rules |
| Edge decay / copy crowding | Medium | High | Dollar edge +17.4 points (CI +4.1 to +26.3); unweighted +7.8; many copy bots possible | Monitor per-bet ROI; reduce size on decay |
| Latency / adverse selection | **High** | Medium–High | Copier sees fills seconds later; 1–2¢ adverse move | Fast polling; accept 1–2¢ slippage; avoid thin markets |
| Fee increase | Low–Medium | Medium | Current 0.05·p·(1−p); platform can change | Recalculate edge at higher fees |
| Liquidity / partial fills | Medium | Medium | 5-share orders are tiny; large tickets are not | Stick to 5-share orders |
| Resolution / oracle dispute | Low | Medium | Sports markets can be disputed or postponed | Prefer major leagues with clear rules |
| Platform / smart-contract risk | Low | **Critical** | Polymarket, Polygon, USDC custody | Limit exposure; withdraw profits |
| Regulatory / jurisdictional | Medium | **Critical** | Access restrictions vary by jurisdiction | Legal review; geo-compliance |
| Data/API risk | Medium | Low–Medium | 410s, DNS flakiness, stale third-party data | Retries; local archive; multi-source checks |
| Model/classifier risk | Medium | Low | "Other" = 24.6% of lots; team-name collisions | Manual review of category filters |
| Behavioral risk | **High** | **High** | Recovery from $0.99 required irrational persistence | Pre-commit rules; automation; stop-loss |

## 8.2 Ruin and drawdown

### The observed $20 path

The ≤$50 min-ticket strategy fell from **$20.00** to **$0.99** in nine days — a **95.2% drawdown** — then recovered to **$146.94**. The trough is not a modeling artifact; it is the cumulative result of ordinary early losses:

- Oct 28: the AC Milan position resolves at a loss; equity closes at $17.04.
- Oct 29: a cluster of soccer/basketball losses.
- Oct 30–Nov 5: further losses; cash falls below $1.
- Nov 6–Nov 9: a few 5-share winners revive the account.

At $0.99, the account is **functionally ruined**: it cannot place a 5-share ticket at $0.50 ($2.50) without a winner first. The recovery is a **lottery-like path**, not a controllable strategy.

### Monte Carlo

| Horizon | Median | P(loss) | P(<$1) | P(≥2×) |
|---|---:|---:|---:|---:|
| 30 bets | $32.59 | 14.5% | 1.2% | 30.2% |
| 60 bets | $42.31 | 10.1% | 2.2% | 55.1% |
| 120 bets | $55.92 | 8.7% | 2.3% | 66.7% |
| 300 bets | $63.16 | 8.5% | 2.2% | 68.6% |
| 786 bets | $62.34 | 8.6% | 2.5% | 29.2% |

The MC's 2.5% ruin probability looks small, but it assumes **independent bets** and **no concurrency constraint**. The actual path hit a 95.2% drawdown, worse than the MC's 95th percentile (78.7%). The tail is fatter than the model.

### Fixed-$5 variants

$5 is 25% of a $20 bankroll. Six consecutive losses wipe the account. The simulator shows **−100%** for every fixed-$5 variant tested. This is not bad luck; it is arithmetic: with a 60% win rate, the probability of six losses in a row is `0.4^6 = 0.41%` per window, and there are many overlapping windows. At 25% of bankroll per bet, ruin is a matter of time.

## 8.3 Concentration

| Cut | Token-level share | Ex-cut remainder |
|---|---:|---:|
| Top 1 | 32.7% | $343,369 |
| Top 5 | 65.1% | $178,062 |
| Top 10 | **93.7%** | **+$31,987** |
| Top 20 | 124.6% | −$125,597 |
| Top 50 | 175.6% | −$385,654 |

The wallet's edge is **not diversified**. If the top 10 tickets had lost instead of won — a plausible outcome at 60% win rates — the wallet would have been **down $446k** instead of up $511k. The strategy is a portfolio of a few large binary bets, not a broad statistical arbitrage.

At $20, concentration is forced: you take 26% of signals and hold ~20 positions, but each position is a binary bet. A cluster of losses in one sport/day can wipe the account. The simulator's 95.2% drawdown is the empirical version of this.

## 8.4 Survivorship and selection

The wallet was identified from the **leaderboard**, i.e. because it is profitable. This creates three biases:

1. **Selection bias.** Among thousands of wallets, some will show a 60% win rate and a $500k PnL by chance. The leaderboard does not publish a multiple-testing correction.
2. **Publication bias.** Wallets that blew up are not on the leaderboard. The observed path is conditional on survival.
3. **Regime bias.** The wallet's large-ticket phase is 15 days old. It may be a hot streak, not a persistent skill.

The small-ticket edge is more robust — 2,014 pre-deposit small-ticket (≤$50) lots, consistent post-deposit, cluster bootstrap excludes zero — but even that is conditional on the wallet's survival and on the copier's ability to observe the signals.

## 8.5 Edge decay and copy crowding

The wallet's edge is small enough that crowding can erase it:

- Pre-game dollar-weighted edge: **+4.1 to +26.3 points** (95% CI), with a point estimate of **+17.4**.
- Small-ticket ≤$50 ROI: **+3.8% to +17.4%** (95% CI).
- A 1¢ adverse move at p=0.50 costs **2%** of stake; a 2¢ move costs **4%**; a 5¢ move costs **10%**, roughly half to two-thirds of the observed per-bet edge.

If a few copy bots start taking the same 5-share orders, the price impact is still small (5 shares is tiny), but the **price at which the copy fills** moves. The wallet's own edge may also decay if its model is discovered or the market becomes more efficient.

## 8.6 Execution risk

| Risk | Detail | Mitigation |
|---|---|---|
| Latency | Data API updates after on-chain inclusion; a copier may see the fill 2–30s later | Poll on-chain logs; pre-authorize orders; accept 1–2¢ slippage |
| Adverse selection | The wallet's fill may be the top of the book; the next ask is worse | Use limit orders at the wallet's price + 1 tick; skip if unfilled |
| Price impact | 5-share orders are negligible; large tickets are not | Only copy small wallet tickets |
| Partial fills | Thin markets may not fill 5 shares at the target | Skip if the book is too thin |
| Fee changes | Platform can raise the 0.05 rate | Recompute edge; stop if fee > 2.5% of notional |
| API reliability | 410s, DNS flakiness, rate limits | Retries, local archive, multiple RPCs |

The 0.5¢ perturbation result (Report 6.7) is the starkest execution warning: the strategy's outcome is not robust to **sub-cent** differences. A real copier cannot control fills to that precision.

## 8.7 Platform and counterparty risk

- **Polymarket / Polygon:** smart-contract risk, bridge risk, USDC depeg risk.
- **Custody:** the proxy wallet holds USDC and CTF tokens; a key compromise or contract bug could lose the balance.
- **Regulatory:** access to Polymarket is restricted in some jurisdictions; tax and reporting obligations vary.
- **Resolution:** sports markets can be postponed, disputed, or resolved by an oracle; the wallet's hold-to-resolution model has no hedge against a wrong resolution.
- **Liquidity:** a market can be thin or halted; a 5-share order is usually fine, but not guaranteed.

These risks are **not** captured in the historical PnL. At $20 the absolute loss is capped at $20, but at $500+ the platform risk becomes material.

## 8.8 Data and model risk

| Risk | Detail | Impact |
|---|---|---|
| Category classifier | "Other" = 24.6% of lots; "Panthers" appears in NFL and NHL | Category PnL may be misattributed |
| Game start times | Some non-sports `game_start_time` may be market end times | Timing analysis approximate for ~5% of lots |
| Resolution timing | Winning redemptions can lag resolution by days; corrected with a 4h model | Capital lock-up and signal selection |
| Stale third-party data | PMWallets $27.59, Vike $30,100 vs actual $1,621.72 | Do not use for risk |
| API gaps | 410 on old endpoints; DNS flakiness | Archive may miss late corrections |
| Leaderboard formula | $552,763 vs $511,819 position PnL | Do not use leaderboard as the PnL target |

## 8.9 Behavioral risk

The $20 path requires an operator to **keep betting after losing 95% of the bankroll**. Most people would stop at $10, $5, or $1. The terminal $146.94 is only available to someone who:

- pre-commits to the drawdown,
- has external income or a separate bankroll,
- or treats the $20 as a lottery ticket.

This is not a strategy property; it is a behavioral precondition. A rational risk manager would size the strategy at **$500+** so that the drawdown is 10.6%, not 95.2%.

## 8.10 Scenario analysis

| Scenario | Assumption | Effect on $20 min-ticket (≤$50) |
|---|---|---|
| Base | Historical fills, 0 slippage | $146.94, 95.2% DD |
| Edge −50% | Per-bet ROI +14.5% → +7.3% | Terminal roughly halves; drawdown similar |
| Slippage +1¢ | Entry price +0.01 | **−97.4%** on the single path (path chaos) |
| Slippage +2¢ | Entry price +0.02 | +577.7% on the single path (not monotonic) |
| Fee 0.10 | Double the fee | Per-bet ROI −~2.4 points; edge still positive but thinner |
| Category decay | NFL/NHL edge → 0 | Pre-game profit falls by ~70%; strategy marginal |
| Copy crowding | 5-share fills at +2 ticks | Similar to +2¢ slippage; path-dependent |
| Platform halt | Withdrawal freeze | 100% of capital at risk |

The scenario table is deliberately not a smooth sensitivity curve: at $20, the path is chaotic, so the outcome is not a monotonic function of the input. That is the risk.

## 8.11 Risk-adjusted verdict

| Capital | Coverage | Max DD | Ruin risk | Verdict |
|---:|---:|---:|---|---|
| $20 | 25.9% | 95.2% | High | **Not viable** |
| $100 | 80.0% | 39.8% | Medium | Fragile |
| $250 | 93.9% | 18.6% | Medium–Low | Borderline |
| $500 | 99.4% (100% of executable) | 10.6% | Low–Medium | Minimum viable |
| $1,000+ | 99.4% (100% of executable) | ≤5.7% | Low | Prudent range |

## 8.12 Bottom line

The $20 strategy is exposed to **near-ruin, concentration, survivorship, and execution chaos** at the same time. Any one of these would be enough to disqualify it as a reliable replication; together they make the NOT REPLICABLE verdict robust. The $500+ version mitigates the capital risk but not the survivorship or edge-decay risk; those require forward validation (Report 10).
