import collections
import datetime
import json
import statistics
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
D = lambda x: Decimal(str(x))


def load(name):
    return [json.loads(line) for line in (Path("normalized") / f"{name}.jsonl").open(encoding="utf-8")]


act = load("activity_all")
trades = [r for r in act if r["type"] == "TRADE"]
reds = [r for r in act if r["type"] == "REDEEM"]
openpos = load("positions_open")
closed = load("positions_closed")

# ---- fee per trade: usdc_size - size*price ----
fees = []
notional = D(0)
for r in trades:
    n = D(r["size"]) * D(r["price"])
    f = D(r["usdc_size"]) - n
    notional += n
    fees.append(f)
print(f"trades={len(trades)} sum(size*price)={notional:,.2f} sum(usdc_size)={sum(D(r['usdc_size']) for r in trades):,.2f}")
print(f"implied fee total={sum(fees):,.2f} min={min(fees):.6f} max={max(fees):,.2f} zero={sum(1 for f in fees if f==0)}")
print(f"official volume_usdc=1,670,521.98  official fees=-40,389.27")

# fee rate distribution
rates = []
for r, f in zip(trades, fees):
    n = D(r["size"]) * D(r["price"])
    if n > 0:
        rates.append(float(f / n))
print("fee rate buckets:", collections.Counter(round(x, 4) for x in rates).most_common(12))

# ---- entry price / size distributions ----
def q(vals, ps=(0, .1, .25, .5, .75, .9, .95, .99, 1)):
    s = sorted(vals)
    return {p: s[min(len(s) - 1, int(p * (len(s) - 1)))] for p in ps}

prices = [float(r["price"]) for r in trades]
sizes_usd = [float(D(r["size"]) * D(r["price"])) for r in trades]
shares = [float(r["size"]) for r in trades]
print("\nprice quantiles:", {k: round(v, 4) for k, v in q(prices).items()})
print("buy notional quantiles:", {k: round(v, 2) for k, v in q(sizes_usd).items()})
print("shares quantiles:", {k: round(v, 2) for k, v in q(shares).items()})
print("price histogram:", collections.Counter(round(float(r["price"]), 1) for r in trades).most_common())
print("notional >= $10k:", sum(1 for x in sizes_usd if x >= 10000), "sum", round(sum(x for x in sizes_usd if x >= 10000), 2))
print("notional >= $1k:", sum(1 for x in sizes_usd if x >= 1000), "sum", round(sum(x for x in sizes_usd if x >= 1000), 2))

# ---- per-token outcome: redeemed => won, else open/lost ----
inv = {}
for r in sorted(trades, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    st = inv.setdefault(t, {"qty": D(0), "cost": D(0), "n": 0, "redeem": D(0), "payout": D(0),
                            "title": r["title"], "outcome": r["outcome"], "condition": r["condition_id"],
                            "event": r["event_slug"], "slug": r["slug"], "first": r["timestamp"], "last": r["timestamp"],
                            "prices": []})
    st["qty"] += D(r["size"]); st["cost"] += D(r["usdc_size"]); st["n"] += 1
    st["last"] = r["timestamp"]; st["prices"].append(float(r["price"]))
for r in reds:
    st = inv[r["token_id"]]
    st["redeem"] += D(r["size"]); st["payout"] += D(r["usdc_size"])

won = [s for s in inv.values() if s["redeem"] > 0]
lost = [s for s in inv.values() if s["redeem"] == 0 and s["qty"] > 0]
print(f"\ntokens: {len(inv)} redeemed(won)={len(won)} open/lost={len(lost)}")
print(f"token win rate = {len(won)/len(inv):.4f}")
print(f"shares won={sum(s['qty'] for s in won):,.0f} lost/open={sum(s['qty'] for s in lost):,.0f} "
      f"share win rate={float(sum(s['qty'] for s in won)/(sum(s['qty'] for s in won)+sum(s['qty'] for s in lost))):.4f}")
avg_win_price = sum(s["cost"] for s in won)/sum(s["qty"] for s in won)
avg_lost_price = sum(s["cost"] for s in lost)/sum(s["qty"] for s in lost)
print(f"avg cost/share won={avg_win_price:.4f} lost/open={avg_lost_price:.4f}")

# calibration by entry price bucket (using first entry price per token)
buckets = [(0, .2), (.2, .4), (.4, .5), (.5, .6), (.6, .8), (.8, 1.01)]
print("\ncalibration by first-entry price bucket:")
print("bucket      n_tok  won   winrate  avgcost  pnl_pre_fee")
for lo, hi in buckets:
    sub = [s for s in inv.values() if lo <= s["prices"][0] < hi]
    if not sub: continue
    w = sum(1 for s in sub if s["redeem"] > 0)
    c = sum(s["cost"] for s in sub); p = sum(s["payout"] for s in sub)
    av = sum(s["cost"]/s["qty"] for s in sub)/len(sub)
    print(f"{lo:.1f}-{hi:.1f}   {len(sub):5d} {w:5d}  {w/len(sub):.3f}   {float(av):.4f}  {float(p-c):12,.0f}")

# ---- concentration by token PnL ----
pnl = []
for t, s in inv.items():
    rem = s["qty"] - s["redeem"]
    # realized payout minus cost of redeemed shares (average cost)
    avg = s["cost"]/s["qty"]
    rp = s["payout"] - avg*s["redeem"]
    pnl.append((rp, s))
pnl.sort(key=lambda x: x[0], reverse=True)
tot = sum(p for p, _ in pnl)
print(f"\ntotal token-level PnL before marking open = {tot:,.2f}")
for k in (1, 5, 10, 50, 100):
    print(f"top {k} share of total PnL = {float(sum(p for p,_ in pnl[:k])/tot):.3f}  sum={float(sum(p for p,_ in pnl[:k])):,.0f}")
for pct in (.05, .10, .20):
    k = int(len(pnl)*pct)
    print(f"top {pct:.0%} ({k} tokens) share = {float(sum(p for p,_ in pnl[:k])/tot):.3f}")
print("\ntop 10 tokens:")
for p, s in pnl[:10]:
    print(f"  {float(p):>12,.2f}  cost={float(s['cost']):>10,.0f} qty={float(s['qty']):>10,.0f} first={s['prices'][0]:.3f} {s['title'][:60]} | {s['outcome']}")

# ---- daily aggregates ----
byday = collections.defaultdict(lambda: {"buy": D(0), "red": D(0), "n": 0})
for r in trades:
    d = datetime.datetime.fromtimestamp(r["timestamp"], datetime.UTC).date().isoformat()
    byday[d]["buy"] += D(r["usdc_size"]); byday[d]["n"] += 1
for r in reds:
    d = datetime.datetime.fromtimestamp(r["timestamp"], datetime.UTC).date().isoformat()
    byday[d]["red"] += D(r["usdc_size"])
print("\ndaily cash flow:")
for d in sorted(byday):
    x = byday[d]
    print(f"  {d}  buys={float(x['buy']):>11,.0f}  redemptions={float(x['red']):>11,.0f}  fills={x['n']}")
