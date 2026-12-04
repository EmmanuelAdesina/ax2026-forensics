import collections
import datetime
import json
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40


def load(name):
    return [json.loads(line) for line in (Path("normalized") / f"{name}.jsonl").open(encoding="utf-8")]


def D(x):
    return Decimal(str(x))


act = load("activity_all")
trades = load("trades_all")
openpos = load("positions_open")
closed = load("positions_closed")
redeemable = load("positions_redeemable")

# dedupe activity by (tx,type,token,size,timestamp)
seen = set()
act_u = []
for r in act:
    k = (r["transaction_hash"], r["type"], r["token_id"], str(r["size"]), r["timestamp"])
    if k in seen:
        continue
    seen.add(k)
    act_u.append(r)
print(f"activity raw={len(act)} unique={len(act_u)} dupes={len(act)-len(act_u)}")

types = collections.defaultdict(list)
for r in act_u:
    types[r["type"]].append(r)

buys = [r for r in act_u if r["type"] == "TRADE"]
reds = [r for r in act_u if r["type"] == "REDEEM"]
deps = [r for r in act_u if r["type"] == "DEPOSIT"]
rebs = [r for r in act_u if r["type"] == "TAKER_REBATE"]

buy_notional = sum(D(r["usdc_size"]) for r in buys)
redeem_notional = sum(D(r["usdc_size"]) for r in reds)
dep_notional = sum(D(r["usdc_size"]) for r in deps)
reb_notional = sum(D(r["usdc_size"]) for r in rebs)
print(f"BUY rows={len(buys)} notional={buy_notional:,.2f} shares={sum(D(r['size']) for r in buys):,.2f}")
print(f"REDEEM rows={len(reds)} proceeds={redeem_notional:,.2f} shares={sum(D(r['size']) for r in reds):,.2f}")
print(f"DEPOSIT rows={len(deps)} amount={dep_notional:,.2f}")
print(f"TAKER_REBATE rows={len(rebs)} amount={reb_notional:,.2f}")

print("\nDeposits:")
for r in sorted(deps, key=lambda x: x["timestamp"]):
    print(" ", datetime.datetime.fromtimestamp(r["timestamp"], datetime.UTC), r["usdc_size"], r["transaction_hash"])

# per-token inventory, average cost
inv = {}
for r in sorted(buys, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    st = inv.setdefault(t, {"qty": D(0), "cost": D(0), "buy_n": 0, "redeem_qty": D(0), "redeem_usdc": D(0),
                            "title": r["title"], "outcome": r["outcome"], "condition": r["condition_id"],
                            "first_ts": r["timestamp"], "last_ts": r["timestamp"]})
    st["qty"] += D(r["size"])
    st["cost"] += D(r["usdc_size"])
    st["buy_n"] += 1
    st["last_ts"] = r["timestamp"]

for r in sorted(reds, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    st = inv.setdefault(t, {"qty": D(0), "cost": D(0), "buy_n": 0, "redeem_qty": D(0), "redeem_usdc": D(0),
                            "title": r["title"], "outcome": r["outcome"], "condition": r["condition_id"],
                            "first_ts": r["timestamp"], "last_ts": r["timestamp"]})
    st["redeem_qty"] += D(r["size"])
    st["redeem_usdc"] += D(r["usdc_size"])

realized = D(0)
redeemed_cost = D(0)
over_redeem = []
for t, st in inv.items():
    if st["redeem_qty"] == 0:
        continue
    avg = st["cost"] / st["qty"] if st["qty"] else D(0)
    cost_out = avg * st["redeem_qty"]
    realized += st["redeem_usdc"] - cost_out
    redeemed_cost += cost_out
    if st["redeem_qty"] > st["qty"] + Decimal("0.000001"):
        over_redeem.append((t, str(st["qty"]), str(st["redeem_qty"]), st["title"]))

print(f"\nreconstructed redemption-basis realized PnL (pre-fee) = {realized:,.2f}")
print(f"cost basis redeemed = {redeemed_cost:,.2f}")
print(f"redemption proceeds = {redeem_notional:,.2f}")
print(f"tokens over-redeemed: {len(over_redeem)}")
for x in over_redeem[:10]:
    print("  ", x)

# unmatched redeems (token with no buys)
unmatched = [r for r in reds if r["token_id"] not in inv or inv[r["token_id"]]["qty"] == 0]
print(f"redeem rows with no matching buy: {len(unmatched)} proceeds={sum(D(r['usdc_size']) for r in unmatched):,.2f}")
for r in unmatched[:5]:
    print("  ", r["title"], r["outcome"], r["usdc_size"], r["transaction_hash"])

# open inventory cost/value
open_cost = D(0)
open_qty = D(0)
for t, st in inv.items():
    rem = st["qty"] - st["redeem_qty"]
    if rem > 0:
        avg = st["cost"] / st["qty"]
        open_cost += avg * rem
        open_qty += rem
open_value = sum(D(p["current_value"]) for p in openpos)
print(f"\nopen inventory from fills: qty={open_qty:,.2f} cost={open_cost:,.2f}")
print(f"open positions API: n={len(openpos)} current_value={open_value:,.2f} "
      f"entry_cost={sum(D(p['entry_cost_usdc']) for p in openpos):,.2f} "
      f"entry_fees={sum(D(p['entry_fees_usdc']) for p in openpos):,.2f} "
      f"unrealized={sum(D(p['unrealized_pnl']) for p in openpos):,.2f} "
      f"realized={sum(D(p['realized_pnl']) for p in openpos):,.2f}")

print(f"\nclosed API: n={len(closed)} realized={sum(D(p['realized_pnl']) for p in closed):,.2f} "
      f"entry_fees={sum(D(p['entry_fees_usdc']) for p in closed):,.2f} "
      f"total_size={sum(D(p['total_size']) for p in closed):,.2f}")
print(f"redeemable API: n={len(redeemable)} value={sum(D(p['current_value']) for p in redeemable):,.2f} "
      f"realized={sum(D(p['realized_pnl']) for p in redeemable):,.2f}")

# cash flow identity
print("\nCASH IDENTITY")
print(f"deposits + rebates + redemptions - buys - open_cost_remaining = "
      f"{dep_notional + reb_notional + redeem_notional - buy_notional - open_cost:,.2f}")
print(f"redemptions + open_value + rebates + (deposits? ignored) - buys = "
      f"{redeem_notional + open_value + reb_notional - buy_notional:,.2f}")
print(f"deposits = {dep_notional:,.2f}; implied external net cash in = {buy_notional + open_value - redeem_notional - reb_notional:,.2f}")
