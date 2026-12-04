#!/usr/bin/env python3
"""Reconstruct the wallet's cash/equity path and drawdowns."""
import datetime
import json
from decimal import Decimal, getcontext

getcontext().prec = 40
D = lambda x: Decimal(str(x))
UTC = datetime.UTC

act = [json.loads(line) for line in open("normalized/activity_all.jsonl", encoding="utf-8")]
act.sort(key=lambda r: r["timestamp"])

# token -> open cost remaining (all buys, no sells)
open_cost = {}
cash = D(0)
deposits = D(0)
redemptions = D(0)
buys = D(0)
rows = []
daily = {}

for r in act:
    ts = r["timestamp"]
    day = datetime.datetime.fromtimestamp(ts, UTC).date().isoformat()
    d = daily.setdefault(day, {"deposit": D(0), "buy": D(0), "redeem": D(0), "n": 0})
    if r["type"] == "DEPOSIT":
        amt = D(r["usdc_size"]); cash += amt; deposits += amt; d["deposit"] += amt
    elif r["type"] == "TRADE":
        amt = D(r["usdc_size"]); cash -= amt; buys += amt; d["buy"] += amt
        open_cost[r["token_id"]] = open_cost.get(r["token_id"], D(0)) + amt
    elif r["type"] == "REDEEM":
        amt = D(r["usdc_size"]); cash += amt; redemptions += amt; d["redeem"] += amt
        # reduce open cost proportionally (approximate: remove token cost on redeem)
        open_cost.pop(r["token_id"], None)
    d["n"] += 1
    invested = sum(open_cost.values())
    rows.append({"ts": ts, "cash": float(cash), "open_cost": float(invested),
                 "equity_cost": float(cash + invested), "type": r["type"]})

# daily snapshots
print("date        deposits      buys   redemptions    cash_end   open_cost   equity_cost")
days = sorted(daily)
peak = 0.0
max_dd = 0.0
peak_day = None
trough_day = None
for day in days:
    d = daily[day]
    snap = [x for x in rows if datetime.datetime.fromtimestamp(x["ts"], UTC).date().isoformat() == day][-1]
    eq = snap["equity_cost"]
    if eq > peak:
        peak = eq; peak_day = day
    dd = (peak - eq) / peak if peak else 0
    if dd > max_dd:
        max_dd = dd; trough_day = day
    print(f"{day} {float(d['deposit']):>11,.0f} {float(d['buy']):>11,.0f} "
          f"{float(d['redeem']):>13,.0f} {snap['cash']:>12,.0f} {snap['open_cost']:>11,.0f} "
          f"{eq:>13,.0f}")

print(f"\ntotal deposits=${float(deposits):,.2f} buys=${float(buys):,.2f} "
      f"redemptions=${float(redemptions):,.2f} final_cash=${float(cash):,.2f}")
print(f"peak equity(cost)={peak:,.2f} on {peak_day}; max drawdown={max_dd:.1%} trough {trough_day}")
print(f"net cash PnL = redemptions + final cash - deposits = "
      f"${float(redemptions + cash - deposits):,.2f}")

# weekly realized PnL (cash basis)
print("\nweekly cash flow:")
week = {}
for r in act:
    dt = datetime.datetime.fromtimestamp(r["timestamp"], UTC)
    key = (dt - datetime.timedelta(days=dt.weekday())).date().isoformat()
    w = week.setdefault(key, {"dep": D(0), "buy": D(0), "red": D(0)})
    if r["type"] == "DEPOSIT": w["dep"] += D(r["usdc_size"])
    elif r["type"] == "TRADE": w["buy"] += D(r["usdc_size"])
    elif r["type"] == "REDEEM": w["red"] += D(r["usdc_size"])
for k in sorted(week):
    w = week[k]
    print(f"  week {k}: dep=${float(w['dep']):>10,.0f} buy=${float(w['buy']):>12,.0f} "
          f"redeem=${float(w['red']):>12,.0f} net_flow=${float(w['red']-w['buy']):>+12,.0f}")
