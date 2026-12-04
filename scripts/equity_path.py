#!/usr/bin/env python3
"""Inspect the $20 min-ticket equity path for the <= $50 universe."""
import datetime
import json
from simulator import load_lots, simulate, wallet_equity_fn

lots = load_lots()
weq = wallet_equity_fn(lots)
r = simulate(lots, "cap50", start=20.0, mode="min", wallet_equity_ts=weq,
             selection=lambda x: x["pregame"] and x["usdc"] <= 50)

# rebuild equity path from per_bet + resolutions (chronological cash)
events = []
for b in r.per_bet:
    events.append((b["ts"], 1, b))
    # resolution time from the lot
    x = next(x for x in lots if x["ts"] == b["ts"] and x["title"] == b["title"] and x["usdc"] <= 50)
    events.append((x["resolve_ts_eff"], 0, b))
events.sort(key=lambda e: (e[0], e[1]))

cash = 20.0
peak = cash
mdd = 0.0
rows = []
for ts, kind, b in events:
    if kind == 0:
        cash += b["payout"]
        eq = cash
        rows.append((ts, eq, b))
        if eq > peak:
            peak = eq
        mdd = max(mdd, (peak - eq) / peak)
    else:
        cash -= b["cost"]
        eq = cash  # positions at cost omitted; cash-only lower bound
        if eq < 0.01:
            pass

# cash-only path underestimates equity while positions open; use event-level equity
# including open positions at cost from the simulator's per-bet ledger.
open_cost = 0.0
cash = 20.0
peak = cash
mdd = 0.0
path = []
for ts, kind, b in events:
    if kind == 0:
        cash += b["payout"]
        open_cost -= b["cost"]
    else:
        cash -= b["cost"]
        open_cost += b["cost"]
    eq = cash + open_cost
    peak = max(peak, eq)
    mdd = max(mdd, (peak - eq) / peak if peak else 0)
    path.append((ts, eq, cash, open_cost, b["title"] if kind else "RESOLVE"))

path.sort()
print(f"bets={len(r.per_bet)} final_equity={r.equity:.2f} mdd={r.max_drawdown:.1%}")
print("\nfirst 25 events:")
for ts, eq, cash, oc, title in path[:25]:
    print(f"{datetime.datetime.fromtimestamp(ts, datetime.UTC)} eq=${eq:6.2f} cash=${cash:6.2f} open=${oc:6.2f} {title[:50]}")

mins = sorted(path, key=lambda p: p[1])[:5]
print("\nlowest equity marks:")
for ts, eq, cash, oc, title in mins:
    print(f"{datetime.datetime.fromtimestamp(ts, datetime.UTC)} eq=${eq:6.2f} cash=${cash:6.2f} open=${oc:6.2f} {title[:50]}")

# daily closes
print("\ndaily close:")
byday = {}
for ts, eq, cash, oc, title in path:
    byday[datetime.datetime.fromtimestamp(ts, datetime.UTC).date().isoformat()] = eq
for d in sorted(byday):
    print(f"  {d} ${byday[d]:.2f}")
