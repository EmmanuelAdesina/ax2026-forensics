import collections
import datetime
import json
from pathlib import Path

UTC = datetime.UTC
lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["net"] = (x["shares"] if x["won"] else 0) - x["usdc"]
    x["dt"] = datetime.datetime.fromtimestamp(x["ts"], UTC)

cut = datetime.datetime(2026, 11, 19, tzinfo=UTC)


def summ(ss, label):
    if not ss:
        return
    cost = sum(x["usdc"] for x in ss); pay = sum(x["shares"] for x in ss if x["won"])
    wr = sum(1 for x in ss if x["won"]) / len(ss)
    print(f"{label:26s} lots={len(ss):5d} cost={cost:>12,.0f} payout={pay:>12,.0f} net={pay-cost:>12,.0f} "
          f"roi={(pay-cost)/cost:>7.1%} wr={wr:.1%}")


print("by BUY date:")
summ([x for x in lots if x["dt"] < cut], "before 2026-11-19")
summ([x for x in lots if x["dt"] >= cut], "2026-11-19 onward")
print()
for a, b in [("2026-10-28", "2026-11-04"), ("2026-11-04", "2026-11-11"), ("2026-11-11", "2026-11-19"),
             ("2026-11-19", "2026-11-25"), ("2026-11-25", "2026-12-01"), ("2026-12-01", "2026-12-05")]:
    aa = datetime.datetime.fromisoformat(a + "T00:00:00+00:00")
    bb = datetime.datetime.fromisoformat(b + "T00:00:00+00:00")
    summ([x for x in lots if aa <= x["dt"] < bb], f"{a}..{b}")

print("\npre-game only, by BUY date:")
summ([x for x in lots if x["pregame"] and x["dt"] < cut], "before 2026-11-19")
summ([x for x in lots if x["pregame"] and x["dt"] >= cut], "2026-11-19 onward")

print("\nlot size before/after deposit:")
for label, ss in [("before", [x for x in lots if x["dt"] < cut]), ("after", [x for x in lots if x["dt"] >= cut])]:
    v = sorted(x["usdc"] for x in ss)
    print(f"  {label}: n={len(v)} median=${v[len(v)//2]:.2f} p90=${v[int(.9*(len(v)-1))]:.2f} max=${v[-1]:,.2f}")

# wallet equity before deposit: deposits + redemptions - buys
act = [json.loads(line) for line in open("normalized/activity_all.jsonl", encoding="utf-8")]
trades = [r for r in act if r["type"] == "TRADE"]
reds = [r for r in act if r["type"] == "REDEEM"]
deps = [r for r in act if r["type"] == "DEPOSIT"]
cash = 0.0
for r in sorted(act, key=lambda x: x["timestamp"]):
    if r["timestamp"] >= int(cut.timestamp()):
        break
    if r["type"] == "DEPOSIT":
        cash += r["usdc_size"]
    elif r["type"] == "TRADE":
        cash -= r["usdc_size"]
    elif r["type"] == "REDEEM":
        cash += r["usdc_size"]
print(f"\nreconstructed cash just before 2026-11-19 deposit: ${cash:,.2f}")
