# Report 3 — Execution Forensics

**Question:** How did the wallet actually trade — maker or taker, entry timing, order constraints, and exit behavior?
**Method:** Full fill archive, fee incidence, Gamma market rules, and a 40-transaction on-chain receipt sample.

---

## 3.1 Side and inventory behavior

| Check | Result |
|---|---|
| Fills | 2,930 |
| BUY | **2,930 (100%)** |
| SELL | **0** |
| MERGE / SPLIT / CONVERSION | **0** |
| REDEEM events | 1,276 |
| Outcome tokens traded | 2,114 |
| Conditions traded | 2,006 |

The wallet is a **pure buy-and-hold-to-resolution** operator. It never sells, never hedges on the same market, and never converts positions. Every realized PnL dollar comes from a redemption at $1.00 (winners) or $0.00 (losers). There is no market-making, no scalping, and no exit discipline to replicate — the only decision is **what to buy, when, and how much**.

This is important for replicability: a copier does not need to mirror exits, only entries. But it also means the wallet has **no stop-loss**; it absorbs 100% losses on losing tickets and waits for resolution. At $20, a single 5-share ticket is small, but a cluster of losses can still wipe the account (Report 6).

## 3.2 Maker vs taker — three independent lines of evidence

### (a) Fee incidence across all fills

| Metric | Value |
|---|---:|
| Fills with fee > 0 | **2,928 / 2,930 (99.93%)** |
| Median implied fee rate | **0.0501** |
| Fee formula | `fee = rate × shares × p × (1 − p)` |
| Fee schedule `rate` | 0.05 for 2,851 lots; 0.03 for 76; 0 for 3 |
| `takerOnly` flag | `true` on the sports fee schedule |

The fee is charged to the **taker** only. A 99.93% fee incidence is decisive: the wallet is a taker on essentially every fill. The two zero-fee fills are consistent with maker fills or a fee-free market, not enough to change the conclusion.

### (b) On-chain transaction decode

Sample transaction: `0xd4bcaa65751701c5ee7cd4c485f70b50b02d2a0ae4e903e173473779c548e031`

| Field | Value |
|---|---|
| Transaction `to` | `0xe111180000d2663c0091e4f400237545b87b996b` (2026 exchange/router) |
| Wallet role | Taker / receiver |
| CTF tokens received by wallet | 5.0 shares of token `0xbabb…74ee` |
| USDC paid by wallet | 2.600000 USDC |
| Fee paid | **0.062400 USDC** (2.4% of notional) |
| Fee recipient | `0x115f48dc2a731aa16251c6d6e1befc42f92accc9` |
| Maker / signer | `0xdb83e85ffd22faa4009273034770f96ffc5b1e50` / `0x79d574537261c196312100f2161c68dd4ea569f7` |

The receipt shows the wallet paying the fee and receiving the CTF tokens; the maker and signer are different addresses. The order struct in the calldata contains `maker`, `signer`, `tokenId`, `makerAmount`, `takerAmount`, `side`, `signatureType`, and a signature. The wallet appears as the taker/receiver, not as the maker/signer.

### (c) Price behavior

The wallet's fills are consistent with taking resting liquidity: it pays the fee, and its average fill prices sit at or near the displayed market price. There is no evidence of posting limit orders and earning rebates. The `taker_rebate` of $12,181.28 in the official stats is a platform rebate program, not evidence of maker behavior.

**Conclusion:** the wallet is a **taker**, with high confidence. The leaderboard's maker/taker label is not used; the fee incidence and on-chain decode are independent.

## 3.3 Order constraints

| Constraint | Observed value | Source |
|---|---|---|
| Minimum order size | **5 shares** on all 2,930 lots | Gamma `order_min_size` |
| Tick size | 0.001 on 2,897 lots; 0.01 on 33 | Gamma `tick_size` |
| Fee rate | 0.05 (most), 0.03 (some), 0 (3) | Gamma `fee_schedule` |
| Negative-risk / augmented | Not used | Market metadata |

The 5-share minimum is the binding constraint for a $20 account. At a typical price of $0.50, one minimum ticket costs **$2.50 plus ~$0.03 fee**. A $20 bankroll can hold at most ~7 such tickets concurrently, which is why the simulator skips most signals (Report 6).

## 3.4 Entry timing

| Metric | Value |
|---|---:|
| Pre-game entries | **2,713 / 2,930 (92.6%)** |
| In-play entries | 217 / 2,930 (7.4%) |
| Median minutes before game start | **226** |
| p10 / p90 before start | 7 / 1,431 minutes |
| Within 30 minutes after start | 75 |
| Within 3 hours after start | 198 |
| Same event-slug date | 75.5% of fills |
| Median lot hold (entry → resolution) | **599 minutes (10.0h)** |
| Median token hold (first buy → redeem) | 916.8 minutes (15.3h) |

The wallet is overwhelmingly a **pre-game** bettor. The median entry is ~3.8 hours before the game, with a long tail of entries days in advance. In-play activity is concentrated in esports (CS2, Dota), NBA, and a few soccer matches; it is not the core strategy.

The earlier analysis briefly inverted this sign and reported 92.6% in-play. That was a timestamp-direction error, corrected by comparing `trade_ts` to `game_start_ts` directly. The corrected result — **92.6% pre-game** — is the one used throughout this package.

## 3.5 Sizing behavior

| Period | Lots | Mean ticket | Median | p90 | p99 | Max |
|---|---:|---:|---:|---:|---:|---:|
| Before 2026-11-19 | 2,138 | $4.48 | **$4.52** | $6.34 | $21.21 | $507.65 |
| After 2026-11-19 | 792 | $2,148.51 | **$244.20** | $5,654.94 | $25,729.25 | **$103,104.76** |

Before the deposit, the wallet traded a tight, small-ticket book: median **$4.52**, 99th percentile **$21.21**, max **$507.65**. After the $400k deposit, the median ticket rose **54×** to **$244.20**, the p90 to **$5,655**, and the max to **$103,105**. The size distribution is the clearest regime break in the dataset.

This is the core of the replicability problem: the $20 account lives entirely in the **pre-deposit** size regime, where the wallet made **+4.4%** on turnover. The large-ticket regime is where the $517k was made, and it is inaccessible at $20.

## 3.6 Slippage and market impact

The archive does not contain order-book snapshots, so the wallet's own price impact cannot be measured directly. Three observations bound it:

1. **Large tickets likely moved the price.** A $103k buy in an NFL moneyline market is a material fraction of typical Polymarket depth. The wallet's average fill price is therefore **not** the price a copier would get after the trade.
2. **Small tickets had negligible impact.** A $1–$10 ticket moves the price by at most a tick or two. Copying at the next tick costs ~0.1–1.0¢, which is 0.2–2% of a $0.50 stake.
3. **The fee is already ~2.4% of notional** at p=0.5 (`0.05 × 0.5 × 0.5 = 1.25%` of notional, or 2.5% of the $0.50 stake). A 5¢ adverse move costs 10% of a $0.50 stake — roughly half to two-thirds of the observed per-bet edge.

The $20 study therefore applies a **slippage sensitivity** (0, 0.5, 1, 2, 3, 5¢) rather than claiming a precise fill model. The result is deliberately not a smooth curve: 0.5¢ and 1¢ push the single $20 path into ruin because they change which 5-share tickets are affordable, while 2¢ and 5¢ remain positive with a lower per-bet edge. The robust conclusion is that the $20 path is **fragile to sub-cent execution differences**, not that a particular slippage level is safe (Report 6.7).

## 3.7 Exit behavior

There are **no exits**. Every position is held to resolution and redeemed (winners) or abandoned (losers). The wallet redeemed **1,276** winning tokens and left **820** worthless losing tickets unredeemed (no cash effect). This means:

- The strategy has **no stop-loss** and **no take-profit**.
- The holding period is the market's resolution time, not a trading decision.
- A copier's capital is locked until resolution (~4h for sports, longer for futures), which is why the $20 account can only hold a handful of positions.

## 3.8 Bottom line

The wallet is a **100% taker, 100% BUY, hold-to-resolution, pre-game sports bettor**. It pays ~$40.7k in fees, receives a $12.2k taker rebate, and never sells. The execution model is simple to describe and simple to copy mechanically — but the **size regime** that generated the profit (median $244, p90 $5,655, max $103k) is not available to a $20 account, and the small-ticket regime it can access is where the wallet's dollar-weighted return was only **+4.4%**.
