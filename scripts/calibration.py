#!/usr/bin/env python3
"""Calibration and Brier scores at lot and token level."""
import collections
import json

lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["p"] = x["price"]

# lot-level Brier (market price as forecast)
for label, rows in (("all lots", lots), ("pre-game", [x for x in lots if x["pregame"]]),
                    ("pre-game <= $50", [x for x in lots if x["pregame"] and x["usdc"] <= 50])):
    brier = sum((x["p"] - (1.0 if x["won"] else 0.0)) ** 2 for x in rows) / len(rows)
    brier_cost = sum(x["usdc"] * (x["p"] - (1.0 if x["won"] else 0.0)) ** 2 for x in rows) / sum(x["usdc"] for x in rows)
    print(f"{label:20s} n={len(rows):5d} Brier(lot)={brier:.4f} Brier(cost-weighted)={brier_cost:.4f}")

# token-level
toks = collections.defaultdict(lambda: {"cost": 0.0, "shares": 0.0, "won": False})
for x in lots:
    t = toks[x["token_id"]]
    t["cost"] += x["usdc"]; t["shares"] += x["shares"]; t["won"] = t["won"] or x["won"]
rows = list(toks.values())
for t in rows:
    t["p"] = t["cost"] / t["shares"]
brier = sum((t["p"] - (1.0 if t["won"] else 0.0)) ** 2 for t in rows) / len(rows)
brier_cost = sum(t["cost"] * (t["p"] - (1.0 if t["won"] else 0.0)) ** 2 for t in rows) / sum(t["cost"] for t in rows)
print(f"{'tokens':20s} n={len(rows):5d} Brier(token)={brier:.4f} Brier(cost-weighted)={brier_cost:.4f}")

# reliability table (pre-game tokens, 0.05 bins)
print("\nreliability (pre-game tokens, cost-weighted):")
bins = collections.defaultdict(lambda: {"n": 0, "cost": 0.0, "wins": 0.0, "shares": 0.0})
for t in rows:
    if t["p"] <= 0 or t["p"] >= 1:
        continue
    b = min(19, int(t["p"] * 20))
    z = bins[b]
    z["n"] += 1; z["cost"] += t["cost"]; z["wins"] += 1.0 if t["won"] else 0.0; z["shares"] += t["shares"]
for b in sorted(bins):
    z = bins[b]
    wr = z["wins"] / z["n"]
    print(f"  {b/20:.2f}-{(b+1)/20:.2f}: n={z['n']:4d} wr={wr:.1%} avgp={z['cost']/z['shares']:.3f} "
          f"edge={wr-z['cost']/z['shares']:+.1%} cost=${z['cost']:,.0f}")
