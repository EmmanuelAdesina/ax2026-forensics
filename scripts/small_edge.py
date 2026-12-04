#!/usr/bin/env python3
"""Statistical strength of the low-impact small-ticket edge."""
import collections
import datetime
import json
import random
from pathlib import Path

lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["net"] = (x["shares"] if x["won"] else 0.0) - x["usdc"]
    x["price_raw"] = x["usdc"] / x["shares"] if x["shares"] else 0.0
    x["dt"] = datetime.datetime.fromtimestamp(x["ts"], datetime.UTC)

CUT = int(datetime.datetime(2026, 11, 19, tzinfo=datetime.UTC).timestamp())


def table(rows, label):
    if not rows:
        return
    cost = sum(x["usdc"] for x in rows)
    pay = sum(x["shares"] for x in rows if x["won"])
    wr = sum(1 for x in rows if x["won"]) / len(rows)
    avgp = sum(x["price_raw"] * x["shares"] for x in rows) / sum(x["shares"] for x in rows)
    print(f"{label:44s} n={len(rows):5d} cost={cost:>12,.0f} net={pay-cost:>11,.0f} "
          f"roi={(pay-cost)/cost:>7.1%} wr={wr:>6.1%} avgp={avgp:.3f} edge={wr-avgp:>+6.1%}")


print("=== by buy date and wallet ticket size (pre-game only) ===")
for period, pred in (("pre-deposit (< Nov 19)", lambda x: x["ts"] < CUT),
                     ("post-deposit (>= Nov 19)", lambda x: x["ts"] >= CUT)):
    print(period)
    for cap in (10, 50, 250, 1000, None):
        if cap is None:
            rows = [x for x in lots if x["pregame"] and pred(x)]
            lab = "  all tickets"
        else:
            rows = [x for x in lots if x["pregame"] and pred(x) and x["usdc"] <= cap]
            lab = f"  ticket <= ${cap:,}"
        table(rows, lab)

print("\n=== cluster bootstrap for low-impact segments (event_slug clusters) ===")
rng = random.Random(99)
for cap in (10, 50, 250, None):
    rows = [x for x in lots if x["pregame"] and (cap is None or x["usdc"] <= cap)]
    by_event = collections.defaultdict(list)
    for x in rows:
        by_event[x["event_slug"]].append(x)
    events = list(by_event)
    boots_roi, boots_edge = [], []
    for _ in range(4000):
        num = den = 0.0
        wins = shares = 0.0
        px = 0.0
        for _ in events:
            for x in by_event[rng.choice(events)]:
                num += x["net"]
                den += x["usdc"]
                wins += 1.0 if x["won"] else 0.0
                shares += 1.0
                px += x["price_raw"]
        boots_roi.append(num / den)
        boots_edge.append(wins / shares - px / shares)
    boots_roi.sort(); boots_edge.sort()
    n = len(boots_roi)
    print(f"ticket <= ${cap if cap else 'all'}: clusters={len(events)} "
          f"ROI CI [{boots_roi[int(.025*n)]:+.1%}, {boots_roi[int(.975*n)]:+.1%}]  "
          f"edge CI [{boots_edge[int(.025*n)]:+.1%}, {boots_edge[int(.975*n)]:+.1%}]")

print("\n=== pre-deposit period: the wallet's actual small-capital result ===")
pre = [x for x in lots if x["ts"] < CUT and x["pregame"]]
table(pre, "all pre-game lots before deposit")
# exclude the single largest winning ticket
pre_sorted = sorted(pre, key=lambda x: x["net"], reverse=True)
table(pre_sorted[1:], "excluding single best ticket")
print(f"best ticket net=${pre_sorted[0]['net']:,.2f} {pre_sorted[0]['title'][:60]}")

print("\n=== small-ticket edge by category (pre-game, ticket <= $50) ===")
for cat in sorted({x["category"] for x in lots}):
    rows = [x for x in lots if x["pregame"] and x["usdc"] <= 50 and x["category"] == cat]
    if len(rows) >= 10:
        table(rows, cat)
