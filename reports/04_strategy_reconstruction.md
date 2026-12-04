# Report 4 — Strategy Reconstruction

**Thesis:** the wallet is a **pre-game sports probability forecaster** that buys and holds to resolution, using taker orders, with no exits and a size regime that changes abruptly after the 2026-11-19 deposit.

---

## 4.1 Strategy statement (precise)

At time `t`, for a sports market with outcome token `i`, the wallet buys `q_i` shares at price `p_i` when its forecast `f_i` exceeds `p_i` by a margin it believes compensates for fees and variance. It holds to resolution, receives `q_i` if the outcome occurs and `0` otherwise, and never sells. The forecast is pre-game: 92.6% of entries occur before `game_start_time`, with a median lead of 226 minutes.

There is no evidence of:

- market-making or liquidity provision;
- momentum/trend following (no sells, no in-play scaling);
- arbitrage across outcomes (no paired YES/NO buys);
- hedging (no offsetting positions in the same condition);
- stop-losses or take-profits.

The only free parameters are **which markets**, **when**, and **how much**. The first two are forecasting; the third is bankroll management.

## 4.2 Universe

| Dimension | Count |
|---|---:|
| Conditions traded | 2,006 |
| Outcome tokens traded | 2,114 |
| Fills | 2,930 |
| Lots (one per fill) | 2,930 |
| Resolved lots | 2,901 |
| Active lots at snapshot | 29 |

### Category mix (lots)

| Category | Lots | Share |
|---|---:|---:|
| Soccer | 933 | 31.8% |
| Other (mostly basketball/baseball/niche) | 722 | 24.6% |
| Tennis | 452 | 15.4% |
| NBA | 220 | 7.5% |
| NFL | 136 | 4.6% |
| NHL | 131 | 4.5% |
| College Football | 131 | 4.5% |
| Esports — CS2 | 93 | 3.2% |
| Esports — Dota 2 | 69 | 2.4% |
| UFC / Boxing | 39 | 1.3% |
| Esports — Valorant | 3 | 0.1% |
| Esports — LoL | 1 | 0.03% |

Soccer is the largest count but not the largest dollar contributor; the dollar PnL is dominated by **NFL, NHL, and Soccer** (Report 5). The classifier uses slug prefixes first (`nfl-`, `nba-`, `nhl-`, `epl-`, etc.) and text fallbacks. It is deterministic and versioned in `scripts/classify.py`. Misclassification risk is concentrated in "Other" (24.6% of lots) and in cross-league team names (e.g., "Panthers" appears in both NFL and NHL). The category PnL table should be read with that caveat.

## 4.3 Timing

| Metric | Value |
|---|---:|
| Pre-game entries | 2,713 (92.6%) |
| In-play entries | 217 (7.4%) |
| Median minutes before start | 226 |
| p10 / p25 / p75 / p90 | 7 / 48 / 685 / 1,431 minutes |
| Within 30 min after start | 75 fills |
| Within 3 h after start | 198 fills |
| Same event-slug date | 75.5% |

By category, pre-game share and median lead:

| Category | Pre-game share | Median lead (min) |
|---|---:|---:|
| College Football | 97.7% | 370 |
| NBA | 99.1% | 568 |
| NFL | 98.5% | 1,428 |
| NHL | 99.2% | 172 |
| Soccer | 95.5% | 209 |
| Tennis | 88.1% | 304 |
| Other | 95.4% | 174 |
| CS2 | 66.7% | 27 |
| Dota 2 | 40.6% | −13 |
| UFC/Boxing | 79.5% | 1,303 |

The wallet is a pre-game bettor in the major sports and becomes an in-play bettor in esports (CS2, Dota 2), where information arrives continuously and the game state is observable. The esports in-play book is small in dollars but explains why the aggregate "7.4% in-play" is not zero.

## 4.4 Entry prices

Pre-game lots with notional ≥ $1:

| Price bucket (all-in) | Lots | Cost | Net | ROI | Win rate | Avg price | **Dollar edge** |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0–0.2 | 5 | $14 | +$29 | 199.0% | 40.0% | 0.127 | +7.8% |
| 0.2–0.4 | 183 | $176,758 | +$161,206 | 91.2% | 38.3% | 0.361 | **+34.9%** |
| 0.4–0.5 | 560 | $375,704 | +$137,312 | 36.5% | 50.7% | 0.456 | +16.8% |
| 0.5–0.6 | 1,229 | $715,305 | +$146,767 | 20.5% | 61.6% | 0.536 | +12.2% |
| 0.6–0.8 | 665 | $179,732 | +$59,689 | 33.2% | 74.9% | 0.653 | **+22.3%** |
| 0.8–1.0 | 67 | $223 | +$22 | 9.9% | 88.1% | 0.844 | +8.9% |

The wallet is not a longshot hunter: only 188 lots (6.9%) are below 0.40, and the share-weighted book sits at **0.495**. The dollar edge is largest in the 0.20–0.40 bucket (+34.9%) and 0.60–0.80 (+22.3%), and thinnest in 0.50–0.60 (+12.2%) — which is where **$715k of the $1.45M** pre-game cost sits. The 0.50–0.60 bucket is still profitable, but it is the least efficient large bucket. That is a **favorite-ish, mid-price forecasting edge**, not a lottery-ticket strategy. The 0.0–0.2 row is five lots and should not be read as an edge estimate.

## 4.5 Sizing and bankroll management

| Period | Lots | Median | p90 | p99 | Max |
|---|---:|---:|---:|---:|---:|
| Pre-deposit (Oct 28–Nov 18) | 2,138 | $4.52 | $6.34 | $21.21 | $507.65 |
| Post-deposit (Nov 19–Dec 3) | 792 | $244.20 | $5,654.94 | $25,729.25 | $103,104.76 |

The size distribution is bimodal by regime:

- **Pre-deposit:** a $5k bankroll making $4–6 tickets. This is consistent with a cautious, high-frequency sampler: 2,138 tickets on $9,580 of turnover, or ~$4.48 average.
- **Post-deposit:** a $400k bankroll making $244 median tickets and occasional $25k–$103k convictions. The top 10 lots are 1.6% of the lot count but 81.8% of realized PnL.

The wallet's sizing is not a fixed fraction of bankroll. The pre-deposit tickets are ~0.09% of the $5k bankroll; the post-deposit median is ~0.06% of the $400k bankroll, but the top tickets are 25% of bankroll. The distribution has a heavy right tail, and that tail is where the profit is.

## 4.6 Exit and holding behavior

- **No sells.** All 2,930 fills are BUY.
- **No merges/splits/conversions.**
- **1,276 redemptions** (winners); **820 worthless losing tickets** left unredeemed.
- Median lot hold: **599 minutes (10.0h)**; median token first-buy→redeem: **916.8 minutes (15.3h)**.
- 75.5% of fills occur on the event's slug date, consistent with same-day sports resolution.

A copier does not need exit logic: buy, wait for resolution, redeem winners. The holding period is short enough (hours) that capital turns over several times per week, which is why the minimum-ticket strategy can compound quickly — and why it can also lose quickly.

## 4.7 Category economics (pre-game only)

| Category | Lots | Cost | Net | ROI | Win rate | **Dollar edge** |
|---|---:|---:|---:|---:|---:|---:|
| NFL | 134 | $107,461 | **+$164,751** | **153.3%** | 61.2% | **+59.4%** |
| NHL | 130 | $182,871 | **+$193,705** | **105.9%** | 70.0% | **+49.7%** |
| Soccer | 891 | $719,692 | +$148,865 | 20.7% | 62.6% | +12.8% |
| College Football | 128 | $68,887 | +$21,986 | 31.9% | 55.5% | +18.0% |
| Dota 2 | 28 | $6,129 | +$7,118 | 116.1% | 75.0% | +33.1% |
| CS2 | 62 | $37,246 | +$7,242 | 19.4% | 64.5% | +12.7% |
| Other | 689 | $193,175 | +$11,721 | 6.1% | 61.1% | +5.5% |
| UFC/Boxing | 31 | $144 | +$86 | 59.5% | 74.2% | +31.8% |
| LoL | 1 | $2 | $0 | 19.5% | 100% | +17.0% |
| **NBA** | 218 | $129,247 | **−$49,642** | **−38.4%** | 52.8% | **−18.7%** |
| Tennis | 398 | $2,839 | −$762 | −26.8% | 62.6% | **−8.0%** |
| Valorant | 3 | $46 | −$46 | −100% | 0% | −50.9% |

Two patterns stand out:

1. **NFL and NHL are the profit engines**, with 106–153% ROI and dollar edges of +50 to +59 points on $290k of cost. NFL entries are priced at 0.385 average — the wallet is buying underdogs/coin-flips and winning 61% of them. That is a genuine forecasting edge, or a very favorable sample.
2. **NBA is a net loser** (−$49.6k, −38.4% ROI, dollar edge −18.7%). The wallet won 52.8% of NBA tickets but lost more dollars than it won, because the losing tickets were larger (e.g., the $36.6k Trail Blazers/Knicks O/U loss). This is the lot-vs-dollar distinction again.
3. **Tennis won 62.6% of tickets but has a −8.0% dollar edge and −26.8% ROI.** Short-priced winners did not cover the larger losing tickets. It is not a profitable category at the dollar level.

## 4.8 What the strategy is not

- **Not a market-making bot.** 100% taker, 99.93% fee incidence.
- **Not a scalper.** No sells; median hold 10h.
- **Not a longshot lottery.** Only 6.9% of lots below 0.40; share-weighted price 0.495.
- **Not diversified.** Top 10 tokens = 93.7% of token-level net PnL.
- **Not a $20 strategy.** The size regime that made the money is post-deposit, median $244, p90 $5,655.

## 4.9 Limitations

1. The category classifier is heuristic; "Other" is 24.6% of lots and may contain misclassified soccer/basketball.
2. `game_start_time` is missing or approximate for some non-sports markets; the timing analysis covers the 2,930 lots with metadata, which is all of them, but a few "game starts" may be market end times.
3. The wallet's forecast model is unobserved. The reconstruction describes **behavior**, not the internal model. We cannot tell whether the edge comes from a proprietary model, superior information, or luck.
4. The post-deposit regime is only 15 days long; its category ROI is a small sample.

## 4.10 Bottom line

The strategy is **pre-game sports probability forecasting with taker buys and hold-to-resolution**, concentrated in NFL/NHL/Soccer, with a small-ticket pre-deposit phase and a large-ticket post-deposit phase. The behavior is simple to copy; the **forecast** is not observed, and the **size** is not accessible at $20. Report 5 tests whether the forecast edge is statistically real; Report 6 tests whether a $20 account can harvest it.
