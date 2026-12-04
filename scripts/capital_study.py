#!/usr/bin/env python3
"""Capital follow-up: exact scaling, min-ticket ladder, walk-forward, slippage, MC.

Usage: python scripts/capital_study.py 100
"""
import datetime
import random
import sys

from simulator import load_lots, simulate, wallet_equity_fn

START = float(sys.argv[1]) if len(sys.argv) > 1 else 100.0
lots = load_lots()
weq = wallet_equity_fn(lots)

print(f"=== capital study: ${START:,.0f} ===")
print("=== exact proportional scaling ===")
ratios = []
for x in lots:
    eq = weq(x["ts"])
    target = x["usdc"] * START / eq
    min_ticket = 5.0 * x["price"]
    ratios.append(target / min_ticket if min_ticket > 0 else 0.0)
ratios.sort()
n = len(ratios)


def q(p):
    i = (n - 1) * p
    lo = int(i)
    hi = min(lo + 1, n - 1)
    f = i - lo
    return ratios[lo] * (1 - f) + ratios[hi] * f


ex = sum(1 for r in ratios if r >= 1)
print(f"signals={n} executable(>=5 shares)={ex} ({ex/n:.2%})")
print(f"median={q(.5):.4f} p90={q(.9):.4f} p99={q(.99):.4f} max={max(ratios):.3f}")

r = simulate(lots, "exact", start=START, mode="exact", wallet_equity_ts=weq)
d = r.as_dict()
print(f"exact-mode: bets={d['bets']} wins={d['wins']} losses={d['losses']} "
      f"equity=${d['equity']:,.2f} roi={d['roi']:.1%} mdd={d['max_drawdown']:.1%}")

print("\n=== min-ticket, pre-game ===")
for label, sel in [
    ("all pre-game", lambda x: x["pregame"]),
    ("wallet ticket <= $50", lambda x: x["pregame"] and x["usdc"] <= 50),
]:
    r = simulate(lots, label, start=START, mode="min", selection=sel, wallet_equity_ts=weq)
    d = r.as_dict()
    bets = [b for b in r.per_bet if b["net"] is not None]
    rets = [b["net"] / b["cost"] for b in bets]
    print(f"{label:22s} bets={d['bets']:5d} equity=${d['equity']:9,.2f} "
          f"roi={d['roi']:8.1%} mdd={d['max_drawdown']:6.1%} "
          f"skipped_cap={d['skipped_capital']:5d} "
          f"mean_bet_roi={sum(rets)/len(rets):+6.1%}")

print("\n=== walk-forward (fresh bankroll, pre-game, min ticket) ===")
for cut in (1794900000, 1795100000, 1795300000, 1795500000):
    label = datetime.datetime.fromtimestamp(cut, datetime.UTC).strftime("%Y-%m-%d")
    r = simulate(lots, f"wf_{label}", start=START, mode="min",
                 selection=lambda x, c=cut: x["pregame"] and x["ts"] >= c,
                 wallet_equity_ts=weq)
    d = r.as_dict()
    print(f"from {label}: bets={d['bets']:4d} equity=${d['equity']:8,.2f} "
          f"roi={d['roi']:8.1%} mdd={d['max_drawdown']:6.1%}")

print("\n=== slippage, wallet ticket <= $50, pre-game ===")
for slip in (0.0, 0.005, 0.01, 0.02, 0.03, 0.05):
    r = simulate(lots, f"slip_{slip}", start=START, mode="min", slip=slip,
                 selection=lambda x: x["pregame"] and x["usdc"] <= 50,
                 wallet_equity_ts=weq)
    d = r.as_dict()
    print(f"slip={slip:5.3f}: bets={d['bets']:4d} equity=${d['equity']:8,.2f} "
          f"roi={d['roi']:8.1%} mdd={d['max_drawdown']:6.1%}")

print("\n=== Monte Carlo, all pre-game min-ticket bets ===")
base = simulate(lots, "mc_base", start=START, mode="min",
                selection=lambda x: x["pregame"], wallet_equity_ts=weq)
bets = [b for b in base.per_bet if b["net"] is not None]
print(f"empirical bets={len(bets)}")
rng = random.Random(4242)
N = 20000
terms, mdds, ruins = [], [], 0
for _ in range(N):
    cash = START
    peak = cash
    mdd = 0.0
    for _ in range(len(bets)):
        b = bets[rng.randrange(len(bets))]
        stake = min(b["cost"], cash)
        if stake < 1.0:
            break
        cash = max(0.0, cash + stake * (b["net"] / b["cost"]))
        peak = max(peak, cash)
        mdd = max(mdd, (peak - cash) / peak if peak else 0.0)
    terms.append(cash)
    mdds.append(mdd)
    ruins += cash < 1.0
terms.sort()
mdds.sort()
print(f"terminal median=${terms[N//2]:,.2f} p5=${terms[int(.05*N)]:,.2f} p95=${terms[int(.95*N)]:,.2f}")
print(f"P(<${START:,.0f})={sum(1 for t in terms if t < START)/N:.1%} "
      f"P(<$1)={ruins/N:.1%} P(>=2x)={sum(1 for t in terms if t >= 2*START)/N:.1%}")
print(f"maxDD median={mdds[N//2]:.1%} p95={mdds[int(.95*N)]:.1%}")

for horizon in (30, 60, 120, 300):
    outs = []
    for _ in range(5000):
        cash = START
        for _ in range(horizon):
            b = bets[rng.randrange(len(bets))]
            stake = min(b["cost"], cash)
            if stake < 1.0:
                break
            cash = max(0.0, cash + stake * (b["net"] / b["cost"]))
        outs.append(cash)
    outs.sort()
    print(f"horizon {horizon:4d}: median=${outs[len(outs)//2]:,.2f} "
          f"P(loss)={sum(1 for x in outs if x < START)/len(outs):.1%} "
          f"P(<$1)={sum(1 for x in outs if x < 1)/len(outs):.1%} "
          f"P(>=2x)={sum(1 for x in outs if x >= 2*START)/len(outs):.1%}")
