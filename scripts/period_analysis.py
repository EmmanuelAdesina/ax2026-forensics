import collections
import datetime
import json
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
deps = [r for r in act if r["type"] == "DEPOSIT"]
openpos = load("positions_open")

# inventory
inv = {}
for r in sorted(trades, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    s = inv.setdefault(t, {"qty": D(0), "cost": D(0), "payout": D(0), "redeem": D(0), "n": 0,
                           "first": r["timestamp"], "last": r["timestamp"], "title": r["title"],
                           "outcome": r["outcome"], "condition": r["condition_id"], "prices": []})
    s["qty"] += D(r["size"]); s["cost"] += D(r["usdc_size"]); s["n"] += 1
    s["last"] = r["timestamp"]; s["prices"].append(float(r["price"]))
for r in reds:
    s = inv[r["token_id"]]
    s["redeem"] += D(r["size"]); s["payout"] += D(r["usdc_size"])

# ---- per-condition structure ----
conds = collections.defaultdict(list)
for t, s in inv.items():
    conds[s["condition"]].append(s)
two_sided = 0
for c, ss in conds.items():
    outs = {s["outcome"] for s in ss}
    if len(ss) > 1 and len(outs) > 1:
        two_sided += 1
print(f"conditions={len(conds)} tokens={len(inv)} two-outcome conditions traded={two_sided}")
multi_token = sum(1 for ss in conds.values() if len(ss) > 1)
print(f"conditions with >1 token bought={multi_token}")
print("tokens per condition:", collections.Counter(len(ss) for ss in conds.values()))

# both sides cost vs payout
both = [(c, ss) for c, ss in conds.items() if len({s['outcome'] for s in ss}) > 1]
if both:
    print("\nboth-side examples:")
    for c, ss in both[:10]:
        cost = sum(s["cost"] for s in ss); pay = sum(s["payout"] for s in ss)
        print(f"  cost={float(cost):>9,.2f} payout={float(pay):>9,.2f} pnl={float(pay-cost):>9,.2f} {ss[0]['title'][:55]}")

# ---- cohort by first entry date ----
cutoffs = [
    ("early_5k", datetime.datetime(2026, 10, 28, tzinfo=UTC), datetime.datetime(2026, 11, 19, tzinfo=UTC)),
    ("post_400k", datetime.datetime(2026, 11, 19, tzinfo=UTC), datetime.datetime(2026, 12, 4, tzinfo=UTC)),
]
print("\ncohort economics (tokens first entered in window):")
for name, a, b in cutoffs:
    ss = [s for s in inv.values() if a <= datetime.datetime.fromtimestamp(s["first"], UTC) < b]
    cost = sum(s["cost"] for s in ss); pay = sum(s["payout"] for s in ss)
    won = sum(1 for s in ss if s["redeem"] > 0)
    print(f"  {name}: tokens={len(ss)} buys={sum(s['n'] for s in ss)} cost={float(cost):,.0f} "
          f"payout={float(pay):,.0f} realized_gross={float(pay-cost):,.0f} winrate={won/len(ss):.3f}")

# ---- bankroll timeline and trade size as % of cash ----
events = []
for r in deps:
    events.append((r["timestamp"], "deposit", D(r["usdc_size"])))
for r in trades:
    events.append((r["timestamp"], "buy", -D(r["usdc_size"])))
for r in reds:
    events.append((r["timestamp"], "redeem", D(r["usdc_size"])))
events.sort()
cash = D(0)
rows = []
for ts, kind, amt in events:
    cash += amt
    rows.append((ts, kind, amt, cash))
# cash before each buy
cash_before = {}
cash = D(0)
for ts, kind, amt in events:
    if kind == "buy":
        cash_before[ts] = cash
    cash += amt
print(f"\nfinal reconstructed cash = {cash:,.2f}")
pcts = []
for r in trades:
    cb = cash_before.get(r["timestamp"])
    if cb and cb > 0:
        pcts.append(float(D(r["usdc_size"]) / cb))
pcts.sort()
print(f"trade notional / cash-before: n={len(pcts)} median={pcts[len(pcts)//2]:.4f} "
      f"p90={pcts[int(.9*(len(pcts)-1))]:.4f} p99={pcts[int(.99*(len(pcts)-1))]:.4f} max={max(pcts):.4f}")

# early only
early_buys = [r for r in trades if r["timestamp"] < 1795000000]
# 1795000000 ~ 2026-11-18
print(f"\nearly (<Nov18) buys={len(early_buys)} notional={sum(D(r['usdc_size']) for r in early_buys):,.2f} "
      f"median={sorted(float(D(r['usdc_size'])) for r in early_buys)[len(early_buys)//2]:.2f}")
late_buys = [r for r in trades if r["timestamp"] >= 1795000000]
print(f"late buys={len(late_buys)} notional={sum(D(r['usdc_size']) for r in late_buys):,.2f} "
      f"median={sorted(float(D(r['usdc_size'])) for r in late_buys)[len(late_buys)//2]:.2f}")

# ---- trade size distribution by price bucket ----
print("\nmedian notional by price bucket:")
for lo, hi in [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]:
    v = sorted(float(D(r["usdc_size"])) for r in trades if lo <= float(r["price"]) < hi)
    if v:
        print(f"  {lo:.1f}-{hi:.1f}: n={len(v)} median={v[len(v)//2]:.2f} p90={v[int(.9*(len(v)-1))]:.2f} max={v[-1]:.2f}")

# ---- holds: time first buy -> redemption ----
holds = [(s["first"], r["timestamp"], s) for r in reds for s in [inv[r["token_id"]]]]
durs = [(b - a) / 60 for a, b, s in holds]
durs.sort()
print(f"\nhold time first-buy -> redeem (minutes): n={len(durs)} median={durs[len(durs)//2]:.1f} "
      f"p10={durs[int(.1*len(durs))]:.1f} p90={durs[int(.9*len(durs))]:.1f} max={durs[-1]:.1f}")

# ---- official pnl series ----
pnl = json.loads((Path("raw") / "user_pnl_max_daily.json").read_text())
pts = pnl["data"]["points"]
print(f"\nofficial pnl points={len(pts)} first={datetime.datetime.fromtimestamp(pts[0]['timestamp'],UTC)} "
      f"last={datetime.datetime.fromtimestamp(pts[-1]['timestamp'],UTC)}")
for p in pts[-10:]:
    print(f"  {datetime.datetime.fromtimestamp(p['timestamp'],UTC).date()} realized={p['realized_pnl']:>12,.2f} "
          f"unreal={p['unrealized_pnl']:>10,.2f} economic={p['economic_pnl']:>12,.2f} volume={p['volume_usdc']:>12,.2f}")
