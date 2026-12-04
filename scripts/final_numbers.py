#!/usr/bin/env python3
"""Final consolidated numbers for the report package."""
import collections
import datetime
import json
import statistics
from decimal import Decimal, getcontext

getcontext().prec = 40
D = lambda x: Decimal(str(x))
UTC = datetime.UTC

act = [json.loads(line) for line in open("normalized/activity_all.jsonl", encoding="utf-8")]
lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["net"] = (x["shares"] if x["won"] else 0.0) - x["usdc"]
    x["price_raw"] = x["price"]
    x["dt"] = datetime.datetime.fromtimestamp(x["ts"], UTC)

trades = [r for r in act if r["type"] == "TRADE"]
reds = [r for r in act if r["type"] == "REDEEM"]
deps = [r for r in act if r["type"] == "DEPOSIT"]

buy_notional = sum(D(r["usdc_size"]) for r in trades)
gross = sum(D(r["size"]) * D(r["price"]) for r in trades)
fees = buy_notional - gross
red_total = sum(D(r["usdc_size"]) for r in reds)
dep_total = sum(D(r["usdc_size"]) for r in deps)
print(f"trades={len(trades)} redemptions={len(reds)} deposits={len(deps)}")
print(f"buy_notional={buy_notional} gross={gross} fees={fees}")
print(f"redemptions={red_total} deposits={dep_total}")

# cash identity
final_cash = dep_total + red_total - buy_notional
print(f"final_cash_identity={final_cash}")
print(f"active_value=$1,621.72 final_equity={final_cash + D('1621.72')}")
print(f"pnl_equity={final_cash + D('1621.72') - dep_total}")

# deposits detail
print("\ndeposits:")
for r in deps:
    print(f"  {datetime.datetime.fromtimestamp(r['timestamp'],UTC)} ${r['usdc_size']:,.2f}")

# ticket sizes
pre_cut = int(datetime.datetime(2026, 11, 19, tzinfo=UTC).timestamp())
for label, rows in (("before deposit", [x for x in lots if x["ts"] < pre_cut]),
                    ("after deposit", [x for x in lots if x["ts"] >= pre_cut])):
    v = sorted(x["usdc"] for x in rows)
    print(f"\n{label}: n={len(v)} mean=${sum(v)/len(v):,.2f} median=${v[len(v)//2]:,.2f} "
          f"p90=${v[int(.9*(len(v)-1))]:,.2f} p99=${v[int(.99*(len(v)-1))]:,.2f} max=${v[-1]:,.2f}")

# top tickets
print("\ntop 12 lots by notional:")
for x in sorted(lots, key=lambda x: x["usdc"], reverse=True)[:12]:
    print(f"  ${x['usdc']:>11,.0f} {'PRE' if x['pregame'] else 'LIVE':4s} "
          f"{'WON' if x['won'] else 'LOST':4s} p={x['price_raw']:.3f} net=${x['net']:>+11,.0f} "
          f"{x['category']:14s} {x['title'][:55]}")

# realized pnl by resolution date and drawdown
by_day = collections.defaultdict(float)
for x in lots:
    if x["resolve_ts"] <= 1796341845:
        by_day[datetime.datetime.fromtimestamp(x["resolve_ts"], UTC).date().isoformat()] += x["net"]
cum = 0.0
peak = 0.0
mdd = 0.0
curve = []
for d in sorted(by_day):
    cum += by_day[d]
    peak = max(peak, cum)
    dd = peak - cum
    mdd = max(mdd, dd)
    curve.append((d, by_day[d], cum))
print(f"\nrealized pnl by resolution date: final={cum:,.2f} max_peak_to_trough=${mdd:,.2f}")
for d, daily, c in curve:
    if abs(daily) > 30000:
        print(f"  {d} daily=${daily:>+12,.0f} cum=${c:>+12,.0f}")

# concentration
nets = sorted((x["net"] for x in lots), reverse=True)
total = sum(nets)
print(f"\ntotal net={total:,.2f}")
for k in (1, 5, 10, 20, 50):
    print(f"  top{k}={sum(nets[:k]):,.2f} ({sum(nets[:k])/total:.1%}) ex-top{k}={sum(nets[k:]):,.2f}")

# token-level win rate
toks = collections.defaultdict(lambda: {"won": False, "cost": 0.0, "payout": 0.0})
for x in lots:
    t = toks[x["token_id"]]
    t["won"] = t["won"] or x["won"]
    t["cost"] += x["usdc"]
    if x["won"]:
        t["payout"] += x["shares"]
print(f"\ntokens={len(toks)} win_rate={sum(1 for t in toks.values() if t['won'])/len(toks):.4%}")

# median hold
holds = sorted((x["resolve_ts"] - x["ts"]) / 60 for x in lots if x["resolve_ts"] > x["ts"])
print(f"hold minutes: median={holds[len(holds)//2]:.0f} p90={holds[int(.9*len(holds))]:.0f}")
