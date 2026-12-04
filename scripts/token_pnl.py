import collections
import datetime
import json
import math
import random
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
D = lambda x: Decimal(str(x))
UTC = datetime.UTC


def load(name):
    return [json.loads(line) for line in (Path("normalized") / f"{name}.jsonl").open(encoding="utf-8")]


act = load("activity_all")
trades = [r for r in act if r["type"] == "TRADE"]
reds = [r for r in act if r["type"] == "REDEEM"]

inv = {}
for r in sorted(trades, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    s = inv.setdefault(t, {"qty": D(0), "cost": D(0), "payout": D(0), "redeem": D(0), "n": 0,
                           "first": r["timestamp"], "last": r["timestamp"], "title": r["title"],
                           "outcome": r["outcome"], "condition": r["condition_id"], "event": r["event_slug"],
                           "prices": [], "notional": D(0)})
    s["qty"] += D(r["size"]); s["cost"] += D(r["usdc_size"]); s["n"] += 1
    s["notional"] += D(r["size"]) * D(r["price"])
    s["last"] = r["timestamp"]; s["prices"].append(float(r["price"]))
for r in reds:
    s = inv[r["token_id"]]
    s["redeem"] += D(r["size"]); s["payout"] += D(r["usdc_size"])

for s in inv.values():
    s["net"] = s["payout"] - s["cost"]
    s["won"] = s["redeem"] > 0
    s["avgprice"] = float(s["cost"] / s["qty"])
    s["firstdt"] = datetime.datetime.fromtimestamp(s["first"], UTC)

net_total = sum(s["net"] for s in inv.values())
print(f"tokens={len(inv)} net_total={float(net_total):,.2f} (fees included in cost)")
print(f"winners={sum(1 for s in inv.values() if s['won'])} losers/open={sum(1 for s in inv.values() if not s['won'])}")

ranked = sorted(inv.values(), key=lambda s: s["net"], reverse=True)
print("\nconcentration of NET token PnL:")
for k in (1, 2, 5, 10, 20, 50, 100, 200):
    sm = sum(s["net"] for s in ranked[:k])
    print(f"  top {k:3d}: {float(sm):>12,.0f}  = {float(sm/net_total):>7.1%} of net")
for pct in (.01, .05, .10, .25):
    k = max(1, int(len(ranked) * pct))
    sm = sum(s["net"] for s in ranked[:k])
    print(f"  top {pct:>4.0%} ({k:4d}): {float(sm):>12,.0f}  = {float(sm/net_total):>7.1%} of net")

print("\nexcluding best tokens, what remains:")
for k in (1, 5, 10, 20, 50):
    print(f"  ex-top-{k}: {float(net_total - sum(s['net'] for s in ranked[:k])):>12,.0f}")

print("\nworst 10:")
for s in ranked[-10:]:
    print(f"  {float(s['net']):>12,.2f} cost={float(s['cost']):>10,.0f} {s['title'][:55]} | {s['outcome']}")

# ---- early vs late concentration ----
def cohort(a, b):
    return [s for s in inv.values() if a <= s["firstdt"] < b]

cut = datetime.datetime(2026, 11, 19, tzinfo=UTC)
for name, ss in [("early_5k", cohort(datetime.datetime(2026, 10, 28, tzinfo=UTC), cut)),
                 ("post_400k", cohort(cut, datetime.datetime(2026, 12, 4, tzinfo=UTC)))]:
    net = sum(s["net"] for s in ss)
    rr = sorted(ss, key=lambda s: s["net"], reverse=True)
    print(f"\n{name}: tokens={len(ss)} net={float(net):,.0f} gross_cost={float(sum(s['cost'] for s in ss)):,.0f}")
    for k in (0, 1, 5, 10):
        rem = net - sum(s["net"] for s in rr[:k]) if k else net
        print(f"  ex-top-{k}: {float(rem):>12,.0f}")
    print(f"  max single net={float(rr[0]['net']):,.0f} ({rr[0]['title'][:50]})")

# ---- size buckets vs edge ----
print("\nby token total cost bucket (proxy for conviction):")
for lo, hi in [(0, 10), (10, 50), (50, 250), (250, 1000), (1000, 10000), (10000, 100000), (100000, 1e9)]:
    ss = [s for s in inv.values() if lo <= float(s["cost"]) < hi]
    if not ss:
        continue
    won = sum(1 for s in ss if s["won"])
    cost = sum(float(s["cost"]) for s in ss); net = sum(float(s["net"]) for s in ss)
    print(f"  ${lo:>7,}-${hi:<9,.0f} n={len(ss):4d} won={won:4d} wr={won/len(ss):.3f} cost={cost:>12,.0f} net={net:>12,.0f} roi={net/cost if cost else 0:>7.1%}")

# ---- per-token first-entry price calibration, net of fees ----
print("\nfirst-entry price vs outcome (all tokens):")
for lo, hi in [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]:
    ss = [s for s in inv.values() if lo <= s["prices"][0] < hi]
    if not ss:
        continue
    won = sum(1 for s in ss if s["won"])
    cost = float(sum(s["cost"] for s in ss)); net = float(sum(s["net"] for s in ss))
    print(f"  p0 {lo:.1f}-{hi:.1f}: n={len(ss):4d} wr={won/len(ss):.3f} avgcost={cost/sum(float(s['qty']) for s in ss):.3f} net={net:>12,.0f} roi={net/cost if cost else 0:>7.1%}")

# ---- calibration: y - p, cluster bootstrap by event ----
pairs = [(s["prices"][0], 1.0 if s["won"] else 0.0, s["event"], float(s["cost"])) for s in inv.values()]
mean_edge = sum((y - p) * c for p, y, e, c in pairs) / sum(c for _, _, _, c in pairs)
print(f"\ncost-weighted (y - first_price) = {mean_edge:.4f} per share")
# event-cluster bootstrap
by_event = collections.defaultdict(list)
for p, y, e, c in pairs:
    by_event[e].append((p, y, c))
events = list(by_event)
rng = random.Random(42)
boots = []
for _ in range(2000):
    samp = [by_event[rng.choice(events)] for _ in events]
    num = den = 0.0
    for grp in samp:
        for p, y, c in grp:
            num += (y - p) * c; den += c
    boots.append(num / den)
boots.sort()
print(f"  event-cluster bootstrap 95% CI: [{boots[50]:.4f}, {boots[1950]:.4f}]")

# ---- win rate vs price logistic-ish summary ----
n = len(pairs)
avgp = sum(p for p, _, _, _ in pairs) / n
avgy = sum(y for _, y, _, _ in pairs) / n
print(f"unweighted n={n} avg first price={avgp:.4f} winrate={avgy:.4f} edge={avgy-avgp:.4f}")
print(f"brier market={sum((y-p)**2 for p,y,_,_ in pairs)/n:.4f} brier constant={sum((y-avgy)**2 for _,y,_,_ in pairs)/n:.4f}")

# ---- multiple buys per token ----
print(f"\nbuys per token: {collections.Counter(s['n'] for s in inv.values()).most_common(10)}")
print(f"tokens with >1 buy: {sum(1 for s in inv.values() if s['n']>1)}")
