import json
import statistics
from pathlib import Path

lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
rates = []
for x in lots:
    p, s, fee = x["usdc"] / x["shares"], x["shares"], x["fee"]
    denom = s * p * (1 - p)
    if denom > 1e-9 and fee > 0:
        rates.append(fee / denom)
rates.sort()
print(f"n={len(rates)} median implied rate={rates[len(rates)//2]:.4f} p10={rates[int(.1*len(rates))]:.4f} p90={rates[int(.9*len(rates))]:.4f}")
from collections import Counter
print("rounded rates:", Counter(round(r, 3) for r in rates).most_common(10))
print("fee schedule rates:", Counter((x.get("fee_schedule") or {}).get("rate") for x in lots).most_common())
print("order min sizes:", Counter(x.get("order_min") for x in lots).most_common())
print("tick sizes:", Counter(x.get("tick") for x in lots).most_common())

# exact scaling feasibility
# wallet equity timeline approximation: use deposits/redemptions/buys
act = [json.loads(line) for line in open("normalized/activity_all.jsonl", encoding="utf-8")]
events = []
for r in act:
    if r["type"] == "DEPOSIT":
        events.append((r["timestamp"], 0, r["usdc_size"]))
    elif r["type"] == "TRADE":
        events.append((r["timestamp"], 1, -r["usdc_size"]))
    elif r["type"] == "REDEEM":
        events.append((r["timestamp"], 2, r["usdc_size"]))
events.sort()
cash = 0.0
equity_at = {}
for ts, kind, amt in events:
    cash += amt
    equity_at[ts] = max(cash, 0.0)  # lower bound; ignores open positions
# evaluate exact scaling target for each lot
feasible = 0
ratios = []
for x in lots:
    eq = equity_at.get(x["ts"])
    if not eq or eq <= 0:
        eq = 5000.0
    scale = 20.0 / eq
    target = x["usdc"] * scale
    min_notional = 5 * (x["usdc"] / x["shares"])
    ratios.append(target / min_notional)
    if target >= min_notional:
        feasible += 1
print(f"\nexact scaling: lots with target >= min notional: {feasible}/{len(lots)}")
ratios.sort()
print(f"target/min_notional median={ratios[len(ratios)//2]:.6f} max={max(ratios):.4f}")
