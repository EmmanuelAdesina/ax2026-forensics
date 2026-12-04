#!/usr/bin/env python3
"""Does the $20 edge survive when we only copy low-impact wallet tickets?"""
import json
from pathlib import Path

from simulator import load_lots, simulate, wallet_equity_fn

lots = load_lots()
weq = wallet_equity_fn(lots)


def run(label, sel, start=20.0):
    r = simulate(lots, label, start=start, mode="min", wallet_equity_ts=weq, selection=sel)
    d = r.as_dict()
    bets = [b for b in r.per_bet if b["net"] is not None]
    wins = sum(1 for b in bets if b["won"])
    gross_cost = sum(b["cost"] for b in bets)
    net = sum(b["net"] for b in bets)
    print(f"{label:34s} bets={d['bets']:4d} skipped={d['skipped_capital']:4d} "
          f"equity=${d['equity']:>9,.2f} roi={d['roi']:>8.1%} mdd={d['max_drawdown']:>6.1%} "
          f"bet_wr={wins/max(1,len(bets)):.3f} bet_roi={net/max(1e-9,gross_cost):+.1%}")
    return {"label": label, "bets": d["bets"], "equity": d["equity"], "roi": d["roi"],
            "mdd": d["max_drawdown"], "bet_wr": wins / max(1, len(bets)),
            "bet_roi": net / max(1e-9, gross_cost), "skipped": d["skipped_capital"]}


results = []
print("=== $20, minimum 5-share ticket, pre-game only, filtered by wallet ticket size ===")
for cap in (None, 10000, 1000, 250, 100, 50, 10):
    if cap is None:
        sel = lambda x: x["pregame"]
        label = "all pre-game signals"
    else:
        sel = lambda x, c=cap: x["pregame"] and x["usdc"] <= c
        label = f"wallet ticket <= ${cap:,}"
    results.append(run(label, sel))

print("\n=== same, but requiring wallet ticket >= $50 (the segment with best ROI) ===")
for cap in (None, 10000, 1000):
    lo = 50
    if cap is None:
        sel = lambda x: x["pregame"] and x["usdc"] >= lo
        label = f"wallet ticket >= ${lo}"
    else:
        sel = lambda x, c=cap: x["pregame"] and lo <= x["usdc"] <= c
        label = f"wallet ticket ${lo}-${cap:,}"
    results.append(run(label, sel))

print("\n=== all signals (pre + in-play), filtered by wallet ticket size ===")
for cap in (None, 1000, 250, 50):
    if cap is None:
        results.append(run("all signals", lambda x: True))
    else:
        results.append(run(f"all signals, ticket <= ${cap:,}", lambda x, c=cap: x["usdc"] <= c))

Path("raw/impact_sim.json").write_text(json.dumps(results, indent=1, default=str))
print("\nsaved raw/impact_sim.json")
