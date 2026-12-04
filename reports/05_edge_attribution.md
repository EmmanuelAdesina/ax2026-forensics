# Report 5 — Edge Attribution

**Question:** Is the profit from a genuine forecasting edge, from sizing, or from luck?
**Answer:** There is a real but **heterogeneous** forecasting edge. Its size depends on how you weight it: **+7.8 points unweighted**, **+17.3 points share-weighted**, and **+17.4 points dollar-weighted** (cluster-bootstrap 95% CI **+4.1 to +26.3**). The **dollar profit** is still mostly a sizing-and-concentration phenomenon: **93.7%** of token-level net PnL comes from 10 tokens, and the wallet's own $5k-scale dollar-weighted return was only **+4.4%**.

---

## 5.1 Headline statistics

| Metric | Value |
|---|---:|
| Tokens traded | 2,114 |
| Token win rate | **60.36%** (1,276 / 2,114) |
| Share-weighted token win rate | 65.4% |
| Average winning cost/share (all-in) | 0.5119 |
| Average losing cost/share (all-in) | 0.4839 |
| Pre-game lots | 2,713 (92.6%) |
| Pre-game lot win rate | 61.6% |
| Pre-game average raw price (unweighted) | 0.538 |
| Pre-game average all-in price (share-weighted) | 0.495 |
| Pre-game **unweighted** win-rate edge | **+7.8 points** |
| Pre-game **share-weighted** edge (all-in) | **+17.3 points** |
| Pre-game **dollar-weighted** edge (raw price) | **+17.4 points** |
| Pre-game dollar-edge bootstrap 95% CI | **+4.1 to +26.3** |
| Pre-game ROI | **+34.9%** |
| In-play lots | 217 (7.4%) |
| In-play ROI | +4.7% |

The three edge measures are not interchangeable:

- **Unweighted:** each lot counts once. 61.6% win rate − 53.8% average raw price = **+7.8 points**. This is the conservative “hit-rate” view.
- **Share-weighted:** each share counts once. 65.4% share-weighted win rate − 49.5% share-weighted all-in price = **+17.3 points**. The wallet buys more shares at lower prices, which lifts this measure.
- **Dollar-weighted:** each dollar of cost counts once. `Σ((won − price) × cost) / Σcost = +17.4 points`. This is the measure that maps to the wallet's PnL, and it is the one used for the economic conclusion.

The earlier draft reported “+12.1 points” by subtracting a share-weighted price from an unweighted win rate. That hybrid is arithmetically reproducible but not a coherent edge measure. It is retained nowhere in this package.

The dollar-weighted edge has a wide confidence interval. Its lower bound (**+4.1 points**) is positive, so the pre-game book is statistically distinguishable from zero — but the interval is consistent with anything from a thin edge to a very large one. The point estimate is not a precision instrument.

## 5.2 Calibration

Brier scores (market price as the forecast; lower is better):

| Sample | n | Brier (lot) | Brier (cost-weighted) |
|---|---:|---:|---:|
| All lots | 2,930 | 0.2303 | 0.2443 |
| Pre-game | 2,713 | 0.2302 | 0.2524 |
| Pre-game, ticket ≤ $50 | 2,266 | 0.2298 | 0.2285 |
| Tokens | 2,114 | 0.2310 | 0.2407 |

A Brier of ~0.23 is normal for binary sports markets; the market is well calibrated overall. The wallet's edge is not a global mispricing — it is a small, bucket-specific improvement over a good market.

### Token-level calibration (pre-game tokens)

| Price bin | Tokens | Cost | Win rate | Avg price | Token ROI |
|---|---:|---:|---:|---:|---:|
| 0.20–0.25 | 29 | $5,813 | 31.0% | 0.224 | −36.2% |
| 0.25–0.30 | 24 | $10,480 | 29.2% | 0.266 | +26.5% |
| 0.30–0.35 | 38 | $13,254 | 42.1% | 0.328 | +181.3% |
| 0.35–0.40 | 42 | $147,218 | 52.4% | 0.384 | +92.7% |
| 0.40–0.45 | 115 | $165,647 | 50.4% | 0.430 | +82.7% |
| 0.45–0.50 | 306 | $204,290 | 51.3% | 0.478 | **−6.8%** |
| 0.50–0.55 | 547 | $538,016 | 58.1% | 0.526 | +26.5% |
| 0.55–0.60 | 324 | $197,754 | 60.5% | 0.563 | +15.9% |
| 0.60–0.65 | 169 | $93,705 | 70.4% | 0.621 | +42.7% |
| 0.65–0.70 | 116 | $52,646 | 75.0% | 0.677 | +45.1% |
| 0.70–0.75 | 105 | $32,071 | 74.3% | 0.711 | **−13.3%** |
| 0.75–0.80 | 64 | $1,270 | 81.2% | 0.784 | +21.2% |
| 0.80–0.85 | 32 | $147 | 81.2% | 0.826 | +11.1% |

Token ROI in the tails is extremely noisy: the 0.30–0.35 bin's +181% is a handful of tickets on $13k, and the 0.70–0.75 bin's −13.3% is $32k. The stable observation is **dispersion**, not a monotonic edge curve. The wallet's largest token bucket, 0.50–0.55 ($538k), earned **+26.5%**, while the adjacent 0.45–0.50 bucket ($204k) lost **−6.8%**. That is not a clean “favorites are better” or “mid-price is better” law.

## 5.3 Price-bucket economics (lot level)

Pre-game lots with notional ≥ $1:

| Price bucket (all-in) | Lots | Cost | Net | ROI | Win rate | Avg price | **Dollar edge** |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0–0.2 | 5 | $14 | +$29 | 199.0% | 40.0% | 0.127 | +7.8% |
| 0.2–0.4 | 183 | $176,758 | +$161,206 | 91.2% | 38.3% | 0.361 | **+34.9%** |
| 0.4–0.5 | 560 | $375,704 | +$137,312 | 36.5% | 50.7% | 0.456 | +16.8% |
| 0.5–0.6 | 1,229 | $715,305 | +$146,767 | 20.5% | 61.6% | 0.536 | +12.2% |
| 0.6–0.8 | 665 | $179,732 | +$59,689 | 33.2% | 74.9% | 0.653 | **+22.3%** |
| 0.8–1.0 | 67 | $223 | +$22 | 9.9% | 88.1% | 0.844 | +8.9% |

The wallet is not a longshot hunter: only **188 lots (6.9%)** are below 0.40, and the share-weighted book sits at **0.495**. The dollar edge is largest in the 0.20–0.40 bucket (+34.9%) and 0.60–0.80 (+22.3%), and thinnest in 0.50–0.60 (+12.2%) — which is where **$715k of the $1.45M** pre-game cost sits. The 0.50–0.60 bucket is still profitable, but it is the least efficient large bucket. That is a **favorite-ish, mid-price forecasting edge**, not a lottery-ticket strategy.

## 5.4 Pre-game vs in-play

| Segment | Lots | Cost | Payout | Net | ROI | Win rate | Avg price | Dollar edge |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pre-game | 2,713 | $1,447,738 | $1,952,763 | **+$505,025** | **+34.9%** | 61.6% | 0.495 | **+17.4%** |
| In-play | 217 | $263,462 | $275,757 | +$12,295 | +4.7% | 59.9% | 0.545 | +4.4% |

**97.6% of the gross profit** comes from pre-game lots. In-play is a small, low-edge side activity, concentrated in CS2/Dota and a few NBA games. The replicable core is pre-game.

For in-play, the dollar edge is not separately bootstrapped because the sample is small and the category mix is unstable (CS2/Dota in-play vs a few large NBA tickets). The point estimate is +4.4% and the ROI is +4.7%: positive, but close enough to the fee and noise that it should not be treated as a standalone edge.

## 5.5 Size buckets

Lot-level, all periods:

| Ticket size | Lots | Cost | Net | ROI | Win rate | **Dollar edge** |
|---|---:|---:|---:|---:|---:|---:|
| $0–$5 | 1,362 | $3,746 | +$381 | 10.2% | 58.8% | +5.2% |
| $5–$10 | 883 | $5,231 | +$596 | 11.4% | 64.8% | +7.8% |
| $10–$50 | 160 | $3,580 | +$372 | 10.4% | 58.8% | +7.7% |
| $50–$250 | 129 | $14,451 | +$3,291 | 22.8% | 65.1% | +14.8% |
| $250–$1,000 | 143 | $78,455 | +$21,330 | 27.2% | 67.1% | +14.7% |
| $1,000–$10,000 | 212 | $752,411 | +$148,335 | 19.7% | 60.8% | +11.9% |
| >$10,000 | 41 | $853,327 | **+$343,016** | **40.2%** | 63.4% | +18.7% |

The **$10k+ bucket is 41 lots (1.4% of the count) but 66% of the net profit**. The small-ticket buckets ($0–$50) are 2,405 lots (82% of the count) but only **$1,349 of net profit** (0.3% of the total). This is the cleanest statement of the replicability problem: the strategy's dollar result is a large-ticket phenomenon.

The ROI pattern is not monotonic — the $1k–$10k bucket earns 19.7%, lower than the $250–$1k bucket at 27.2% — which is consistent with the wallet sizing up into a thinner part of its edge, not with a clean “bigger = better” skill gradient.

## 5.6 Category attribution (pre-game)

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
2. **NBA and Tennis are dollar losers despite respectable hit rates.** NBA won 52.8% of tickets but has a −18.7% dollar edge; Tennis won 62.6% but has a −8.0% dollar edge. In both cases the losing tickets were larger than the winners. This is the lot-vs-dollar distinction again: a positive hit rate can coexist with negative dollar ROI.

The category mix matters for a copier: copying only NFL/NHL avoids the NBA/Tennis drag but also misses the soccer volume. The $20 study tests both.

## 5.7 Concentration

Token-level ($510,206.56 net):

| Cut | Net | Share | Ex-cut |
|---|---:|---:|---:|
| Top 1 | $166,838 | 32.7% | $343,369 |
| Top 5 | $332,144 | 65.1% | $178,062 |
| Top 10 | $478,220 | 93.7% | **+$31,987** |
| Top 20 | $635,804 | 124.6% | **−$125,597** |
| Top 50 | $895,861 | 175.6% | **−$385,654** |

Lot-level ($517,320.44 realized):

| Cut | Net | Share | Ex-cut |
|---|---:|---:|---:|
| Top 1 | $167,047 | 32.3% | $350,273 |
| Top 5 | $330,153 | 63.8% | $187,167 |
| Top 10 | $423,347 | 81.8% | **+$93,974** |
| Top 20 | $557,150 | 107.7% | **−$39,830** |
| Top 50 | $779,193 | 150.6% | **−$261,872** |

Both views agree: **the wallet is not a broad winner**. The token-level view is the economic position view; the lot-level view is the fill view. The token-level ex-top-10 (+$32k) is the more conservative test, and it says the remaining 2,104 tokens made **+$32k on ~$1.6M of turnover**, or about **+2%**. That is a thin edge, not a money printer.

## 5.8 The lot-vs-dollar distinction

The wallet's **unweighted** pre-game edge is +7.8 points and its **dollar-weighted** edge is +17.4 points. Yet its **pre-deposit dollar-weighted return** is only **+4.4%**:

- Pre-deposit pre-game lots: 2,017 lots, $9,305 cost, **+$406 net**, +4.4% ROI.
- Pre-deposit ticket ≤$10: 1,982 lots, $7,975 cost, **+$915 net**, +11.5% ROI, +7.8-point edge.
- Pre-deposit ticket ≤$50: 2,014 lots, $8,696 cost, **+$868 net**, +10.0% ROI, +7.7-point edge.
- Pre-deposit all tickets: the handful of larger losing tickets (including a $507.65 max) turn the +10% small-ticket result into +4.4% overall.

This is the central economic fact of the investigation: **the wallet's edge is real at the ticket level, but its dollar PnL is a sizing-and-concentration outcome, not a scalable per-dollar edge.** The small tickets are a +10% business; the large tickets are a concentrated bet that happened to pay.

After the deposit, the wallet's all-ticket ROI rises to **+35.1%** on $1.44M, but 81.8% of that comes from 10 lots and 107.7% from 20. The large-ticket ROI is not a clean scaling of the small-ticket edge; it is a different, concentrated book.

## 5.9 Is the edge statistically real?

| Test | Result | Interpretation |
|---|---|---|
| Pre-game dollar edge, event-cluster bootstrap | **+17.4%**, 95% CI **+4.1% to +26.3%** | Positive, wide |
| Pre-game ≤$10 universe, event-cluster bootstrap | ROI **+5.6% to +16.8%**; unweighted edge **+2.8% to +8.1%** | Positive |
| Pre-game ≤$50 universe, event-cluster bootstrap | ROI **+3.8% to +17.4%**; unweighted edge **+3.1% to +8.2%** | Positive |
| Simulated $20 ≤$10 subset (184 bets) | ROI **+8.5%**, CI **−8.5% to +24.7%** | **Not significant** |
| Simulated $20 ≤$50 subset (344 bets) | ROI **+14.5%**, CI **+2.2% to +26.3%** | Positive |
| Simulated $20 all pre-game (703 bets) | ROI **+20.3%**, CI **+8.8% to +31.1%** | Positive |

Two different intervals appear here and they answer different questions:

- The **universe** intervals resample all pre-game lots by event. They say the wallet's historical small-ticket book had a positive edge.
- The **simulated** intervals resample only the bets the $20 account actually placed. They say whether the *executed subset* was positive. The ≤$10 subset is too small and too path-selected to establish significance; the ≤$50 subset is significant.

Caveats that no bootstrap fixes:

1. **Survivorship.** The wallet was selected from the leaderboard because it is profitable. Its edge may not generalize to future markets.
2. **Overlapping events.** Clustering by event slug reduces, but does not eliminate, correlation across tokens in the same game.
3. **Model unobserved.** We see the bets, not the forecast. A copier free-rides on the wallet's information but cannot reproduce it if the wallet stops trading.
4. **Regime change.** 97% of the profit is post-deposit and on/after Nov 21; the pre-deposit dollar-weighted return is +4.4%. The large-ticket regime is only 15 days old.
5. **Multiple comparisons.** The price/category buckets were examined after the fact. The strongest-looking bucket (+181% in 0.30–0.35) is a small-sample artifact, not a discovered law.

## 5.10 Limitations

1. The category classifier is heuristic; “Other” is 24.6% of lots and may contain misclassified soccer/basketball.
2. `game_start_time` is missing or approximate for some non-sports markets; the timing analysis covers all 2,930 lots, but a few “game starts” may be market end times.
3. The wallet's forecast model is unobserved. The reconstruction describes **behavior**, not the internal model. We cannot tell whether the edge comes from a proprietary model, superior information, or luck.
4. The post-deposit regime is only 15 days long; its category ROI is a small sample.
5. Token-level ROI by price bucket is noisy; the tails have fewer than 50 tokens and should not be read as stable edge estimates.

## 5.11 Bottom line

- **Forecasting edge:** real and statistically positive on the dollar-weighted measure (+17.4 points, CI +4.1 to +26.3), but heterogeneous by price and category. The unweighted edge is only +7.8 points.
- **Dollar PnL:** 93.7% from 10 tokens; ex-top-10 the wallet made +$32k on $1.6M (+2%).
- **Sizing:** the wallet's big dollars are in a thinner part of the edge (0.50–0.60, +12.2 dollar edge), and its dollar PnL is a concentration outcome, not a clean scaling law.
- **Replicability:** the edge is harvestable only if you can (a) observe the signals in time, (b) take enough of them to diversify, and (c) survive the drawdown. At $20, (b) and (c) fail (Report 6).
