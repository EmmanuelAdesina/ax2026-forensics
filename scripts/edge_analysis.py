import collections
import datetime
import json
import random
from pathlib import Path

UTC = datetime.UTC
NORM = Path("normalized")


def load(name):
    return [json.loads(line) for line in (NORM / f"{name}.jsonl").open(encoding="utf-8")]


lots = load("lots_enriched")
print(f"lots={len(lots)}")

# classify timing
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["net"] = (x["shares"] if x["won"] else 0.0) - x["usdc"]
    x["entry_price"] = x["usdc"] / x["shares"] if x["shares"] else 0.0

print(f"pre-game lots={sum(1 for x in lots if x['pregame'])} ({sum(1 for x in lots if x['pregame'])/len(lots):.1%})")
print(f"in-play lots={sum(1 for x in lots if not x['pregame'])}")

def summarize(ss, label):
    if not ss:
        return
    cost = sum(x["usdc"] for x in ss)
    payout = sum(x["shares"] for x in ss if x["won"])
    net = payout - cost
    wins = sum(1 for x in ss if x["won"])
    avgp = sum(x["entry_price"] * x["shares"] for x in ss) / sum(x["shares"] for x in ss)
    print(f"{label:34s} n={len(ss):5d} cost={cost:>12,.0f} net={net:>12,.0f} roi={net/cost if cost else 0:>7.1%} "
          f"wr={wins/len(ss):>6.1%} avgp={avgp:.3f} edge={wins/len(ss)-avgp:>+6.1%}")

print("\n=== timing ===")
summarize([x for x in lots if x["pregame"]], "pre-game")
summarize([x for x in lots if not x["pregame"]], "in-play")

print("\n=== lot size buckets ===")
for lo, hi in [(0, 5), (5, 10), (10, 50), (50, 250), (250, 1000), (1000, 10000), (10000, 1e9)]:
    summarize([x for x in lots if lo <= x["usdc"] < hi], f"${lo:,}-${hi:,.0f}")

print("\n=== pre-game lot size buckets ===")
for lo, hi in [(0, 5), (5, 10), (10, 50), (50, 250), (250, 1000), (1000, 10000), (10000, 1e9)]:
    summarize([x for x in lots if x["pregame"] and lo <= x["usdc"] < hi], f"${lo:,}-${hi:,.0f}")

print("\n=== entry price buckets (pre-game, lots >= $1) ===")
for lo, hi in [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]:
    summarize([x for x in lots if x["pregame"] and x["usdc"] >= 1 and lo <= x["entry_price"] < hi], f"p {lo:.1f}-{hi:.1f}")

print("\n=== entry price buckets (pre-game, lots < $10) ===")
for lo, hi in [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]:
    summarize([x for x in lots if x["pregame"] and x["usdc"] < 10 and lo <= x["entry_price"] < hi], f"p {lo:.1f}-{hi:.1f}")

print("\n=== category (pre-game) ===")
for cat in sorted({x["category"] for x in lots}):
    summarize([x for x in lots if x["pregame"] and x["category"] == cat], cat)

print("\n=== category (in-play) ===")
for cat in sorted({x["category"] for x in lots}):
    summarize([x for x in lots if not x["pregame"] and x["category"] == cat], cat)

# token-level calibration with correct pregame definition
toks = collections.defaultdict(lambda: {"cost": 0.0, "payout": 0.0, "shares": 0.0, "won": False,
                                        "first_ts": 10**18, "pregame": None, "cat": None, "title": ""})
for x in lots:
    t = toks[x["token_id"]]
    t["cost"] += x["usdc"]; t["shares"] += x["shares"]
    t["won"] = t["won"] or x["won"]
    if x["ts"] < t["first_ts"]:
        t["first_ts"] = x["ts"]; t["pregame"] = x["pregame"]; t["cat"] = x["category"]; t["title"] = x["title"]
for x in lots:
    if x["won"]:
        toks[x["token_id"]]["payout"] += x["shares"]

print("\n=== token-level by avg price (pre-game tokens) ===")
for lo, hi in [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]:
    ss = [t for t in toks.values() if t["pregame"] and lo <= t["cost"]/t["shares"] < hi]
    if not ss:
        continue
    cost = sum(t["cost"] for t in ss); pay = sum(t["payout"] for t in ss)
    wr = sum(1 for t in ss if t["won"]) / len(ss)
    avgp = sum(t["cost"]/t["shares"]*t["shares"] for t in ss) / sum(t["shares"] for t in ss)
    print(f"  p {lo:.1f}-{hi:.1f}: n={len(ss):4d} wr={wr:.1%} avgp={avgp:.3f} edge={wr-avgp:+.1%} "
          f"cost={cost:>11,.0f} net={pay-cost:>11,.0f} roi={(pay-cost)/cost:>7.1%}")

# token-level by total cost
print("\n=== token-level by total cost (pre-game tokens) ===")
for lo, hi in [(0, 10), (10, 50), (50, 250), (250, 1000), (1000, 10000), (10000, 1e9)]:
    ss = [t for t in toks.values() if t["pregame"] and lo <= t["cost"] < hi]
    if not ss:
        continue
    cost = sum(t["cost"] for t in ss); pay = sum(t["payout"] for t in ss)
    wr = sum(1 for t in ss if t["won"]) / len(ss)
    print(f"  ${lo:>6,}-${hi:<9,.0f} n={len(ss):4d} wr={wr:.1%} cost={cost:>12,.0f} net={pay-cost:>12,.0f} roi={(pay-cost)/cost:>7.1%}")

# event-cluster bootstrap for pre-game edge
by_event = collections.defaultdict(list)
for t in toks.values():
    if t["pregame"]:
        by_event[t["title"]].append(t)
# group by title is weak; use lots' event_slug
by_event = collections.defaultdict(list)
for x in lots:
    if x["pregame"]:
        by_event[x["event_slug"]].append(x)
events = list(by_event)
boots = []
rng = random.Random(11)
for _ in range(2000):
    num = den = 0.0
    for _ in events:
        for x in by_event[rng.choice(events)]:
            num += ((1.0 if x["won"] else 0.0) - x["entry_price"]) * x["usdc"]
            den += x["usdc"]
    boots.append(num / den)
boots.sort()
print(f"\npre-game cost-weighted (y-p) bootstrap 95% CI: [{boots[50]:+.4f}, {boots[1950]:+.4f}]")
