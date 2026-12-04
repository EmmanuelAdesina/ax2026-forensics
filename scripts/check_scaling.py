import datetime
import json
import sys

sys.path.insert(0, "scripts")
from simulator import load_lots, wallet_equity_fn

lots = load_lots()
weq = wallet_equity_fn(lots)
rows = []
for x in lots:
    eqv = weq(x["ts"])
    target = x["usdc"] * 20.0 / eqv if eqv > 0 else 0.0
    min_ticket = 5.0 * x["price"]
    ratio = target / min_ticket if min_ticket > 0 else 0.0
    rows.append((ratio, target, x))

vals = sorted(r[0] for r in rows)


def pct(p):
    i = (len(vals) - 1) * p
    lo = int(i)
    hi = min(lo + 1, len(vals) - 1)
    f = i - lo
    return vals[lo] * (1 - f) + vals[hi] * f


print("n", len(vals), "median", pct(0.5), "p90", pct(0.9), "p99", pct(0.99), "max", max(vals))
print("count >=1", sum(1 for v in vals if v >= 1))
print("largest scaled targets:")
for ratio, target, x in sorted(rows, key=lambda r: -r[0])[:8]:
    print(
        f"ratio={ratio:.3f} target=${target:.2f} wallet=${x['usdc']:.2f} "
        f"p={x['price']:.4f} shares={x['shares']:.3f} ts={x['ts']} "
        f"title={str(x.get('title',''))[:70]!r} outcome={x.get('outcome')!r} won={x['won']}"
    )

# pre-deposit split
cut = int(datetime.datetime(2026, 11, 19, tzinfo=datetime.UTC).timestamp())
for label, ss in [
    ("pre-deposit all", [x for x in lots if x["ts"] < cut]),
    ("pre-deposit pregame", [x for x in lots if x["ts"] < cut and x["ts"] < x["game_start_ts"]]),
    ("pre-deposit pregame <=50", [x for x in lots if x["ts"] < cut and x["ts"] < x["game_start_ts"] and x["usdc"] <= 50]),
    ("pre-deposit pregame <=10", [x for x in lots if x["ts"] < cut and x["ts"] < x["game_start_ts"] and x["usdc"] <= 10]),
]:
    cost = sum(x["usdc"] for x in ss)
    net = sum((x["shares"] if x["won"] else 0.0) - x["usdc"] for x in ss)
    print(f"{label}: n={len(ss)} cost=${cost:,.2f} net=${net:,.2f} roi={net/cost if cost else 0:.1%}")
