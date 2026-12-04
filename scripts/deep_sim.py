#!/usr/bin/env python3
"""Distributional $20 study: Monte Carlo, capital ladder, walk-forward."""
import json
import math
import random
from pathlib import Path

from simulator import load_lots, simulate, wallet_equity_fn, END_TS

OUT = Path("raw/deep_sim.json")
lots = load_lots()
weq = wallet_equity_fn(lots)


def stats(xs):
    xs = sorted(xs)
    if not xs:
        return {}
    n = len(xs)
    def q(p):
        return xs[min(n - 1, int(p * (n - 1)))]
    return {"n": n, "mean": sum(xs) / n, "p5": q(.05), "p25": q(.25), "median": q(.5),
            "p75": q(.75), "p95": q(.95), "min": xs[0], "max": xs[-1]}


# ---------------------------------------------------------------------------
# 1. Empirical per-bet returns of the min-ticket copy strategy
# ---------------------------------------------------------------------------
r = simulate(lots, "min_all", start=20.0, mode="min", wallet_equity_ts=weq)
bets = [b for b in r.per_bet if b["net"] is not None]
rets = [b["net"] / b["cost"] for b in bets]
wins = [b for b in bets if b["won"]]
losses = [b for b in bets if not b["won"]]
print(f"min-size bets resolved: {len(bets)}  wins={len(wins)} losses={len(losses)}")
print(f"per-bet ROI: mean={sum(rets)/len(rets):+.3f} median={sorted(rets)[len(rets)//2]:+.3f} "
      f"win_rate={len(wins)/len(bets):.3f}")
print(f"avg stake=${sum(b['cost'] for b in bets)/len(bets):.3f} "
      f"avg win=${sum(b['net'] for b in wins)/max(1,len(wins)):.3f} "
      f"avg loss=${sum(b['net'] for b in losses)/max(1,len(losses)):.3f}")
# concentration of simulated profit
pnl = sorted((b["net"] for b in bets), reverse=True)
total = sum(pnl)
print(f"simulated total net=${total:.2f}; top1={pnl[0]:.1f} ({pnl[0]/total:.1%}), "
      f"top5={sum(pnl[:5]):.1f} ({sum(pnl[:5])/total:.1%}), "
      f"top10={sum(pnl[:10]):.1f} ({sum(pnl[:10])/total:.1%}), "
      f"ex-top10={sum(pnl[10:]):.2f}")
print("by category:", {c: round(sum(b['net'] for b in bets if b['category'] == c), 1)
                       for c in sorted({b['category'] for b in bets})})

# ---------------------------------------------------------------------------
# 2. Monte Carlo of a $20 minimum-ticket account using empirical bet returns
# ---------------------------------------------------------------------------
# Stake model: 5 shares at the observed price, capped by cash. Each draw is one
# resolved bet (cost, payout). This isolates sequence risk from signal availability.
mc = []
rng = random.Random(4242)
N_PATHS = 20000
for _ in range(N_PATHS):
    cash = 20.0
    peak = cash
    mdd = 0.0
    ruined = False
    bets_taken = 0
    # draw a sequence of 616 bets with replacement (same horizon as simulation)
    for _ in range(len(bets)):
        b = bets[rng.randrange(len(bets))]
        stake = min(b["cost"], cash)
        if stake < 1.0:
            ruined = True
            break
        # scale payout proportionally to stake; per-bet ROI is stake-independent
        ret = b["net"] / b["cost"]
        cash += stake * ret
        cash = max(cash, 0.0)
        bets_taken += 1
        peak = max(peak, cash)
        mdd = max(mdd, (peak - cash) / peak if peak else 0)
    mc.append({"terminal": cash, "mdd": mdd, "bets": bets_taken, "ruined": cash < 1.0})

terms = [m["terminal"] for m in mc]
mdds = [m["mdd"] for m in mc]
print(f"\nMonte Carlo {N_PATHS} paths, {len(bets)}-bet horizon:")
print(f"  terminal: median=${sorted(terms)[len(terms)//2]:.2f} "
      f"p5=${sorted(terms)[int(.05*len(terms))]:.2f} p95=${sorted(terms)[int(.95*len(terms))]:.2f}")
print(f"  P(terminal < $20)={sum(1 for t in terms if t < 20)/len(terms):.1%}  "
      f"P(terminal < $1)={sum(1 for m in mc if m['ruined'])/len(mc):.1%}  "
      f"P(terminal >= $100)={sum(1 for t in terms if t >= 100)/len(terms):.1%}")
print(f"  maxDD median={sorted(mdds)[len(mdds)//2]:.1%} p95={sorted(mdds)[int(.95*len(mdds))]:.1%}")

# shorter horizons (realistic forward test of 30/60/120 bets)
for horizon in (30, 60, 120, 300):
    outs = []
    for _ in range(5000):
        cash = 20.0
        for _ in range(horizon):
            b = bets[rng.randrange(len(bets))]
            stake = min(b["cost"], cash)
            if stake < 1.0:
                break
            cash = max(0.0, cash + stake * (b["net"] / b["cost"]))
        outs.append(cash)
    outs.sort()
    print(f"  horizon {horizon:4d}: median=${outs[len(outs)//2]:.2f} "
          f"P(loss)={sum(1 for x in outs if x < 20)/len(outs):.1%} "
          f"P(<$1)={sum(1 for x in outs if x < 1)/len(outs):.1%} "
          f"P(>=2x)={sum(1 for x in outs if x >= 40)/len(outs):.1%}")

# ---------------------------------------------------------------------------
# 3. Capital ladder (deterministic replay)
# ---------------------------------------------------------------------------
print("\ncapital ladder (min-size copy, all pre-game signals):")
ladder = []
for start in (20, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000):
    rr = simulate(lots, f"cap{start}", start=float(start), mode="min",
                  wallet_equity_ts=weq, selection=lambda x: x["pregame"])
    d = rr.as_dict()
    ladder.append({"start": start, **{k: d[k] for k in
                  ("bets", "skipped_capital", "equity", "roi", "max_drawdown", "time_locked")}})
    print(f"  ${start:>6,}: bets={d['bets']:4d} skipped={d['skipped_capital']:4d} "
          f"equity=${d['equity']:>10,.2f} roi={d['roi']:>8.1%} mdd={d['max_drawdown']:>6.1%}")

# ---------------------------------------------------------------------------
# 4. Walk-forward: fresh $20 at successive dates
# ---------------------------------------------------------------------------
print("\nwalk-forward: fresh $20, min-size copy, pre-game only")
wf = []
for cut in (1794900000, 1795100000, 1795300000, 1795500000):
    import datetime
    label = datetime.datetime.fromtimestamp(cut, datetime.UTC).strftime("%Y-%m-%d")
    rr = simulate(lots, f"wf{label}", start=20.0, mode="min", wallet_equity_ts=weq,
                  selection=lambda x, c=cut: x["pregame"] and x["ts"] >= c)
    d = rr.as_dict()
    wf.append({"cut": cut, "date": label, **{k: d[k] for k in
               ("bets", "equity", "roi", "max_drawdown")}})
    print(f"  from {label}: bets={d['bets']:4d} equity=${d['equity']:>8,.2f} "
          f"roi={d['roi']:>8.1%} mdd={d['max_drawdown']:>6.1%}")

OUT.write_text(json.dumps({"bets": bets, "mc": mc[:2000], "ladder": ladder, "walkforward": wf},
                          indent=1, default=str))
print(f"\nsaved {OUT}")
