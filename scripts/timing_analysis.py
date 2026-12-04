import collections
import datetime
import json
from pathlib import Path

UTC = datetime.UTC
NORM = Path("normalized")


def load(name):
    p = NORM / f"{name}.jsonl"
    return [json.loads(line) for line in p.open(encoding="utf-8")]


def parse_dt(s):
    if not s:
        return None
    s = s.replace(" ", "T")
    if s.endswith("+00"):
        s = s[:-3] + "+00:00"
    try:
        d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception:
        return None


mk = {m["condition_id"]: m for m in load("markets")}
lots = load("lots")
print(f"markets={len(mk)} lots={len(lots)}")

enriched = []
missing = 0
for x in lots:
    m = mk.get(x["condition_id"])
    if not m:
        missing += 1
        continue
    gs = parse_dt(m.get("game_start_time")) or parse_dt(m.get("event_start_time")) or parse_dt(m.get("end_date"))
    x = dict(x)
    x["game_start_ts"] = int(gs.timestamp()) if gs else None
    x["category_meta"] = m.get("event_tags") or []
    x["order_min"] = m.get("order_min_size")
    x["tick"] = m.get("tick_size")
    x["fee_schedule"] = m.get("fee_schedule")
    enriched.append(x)

print(f"enriched={len(enriched)} missing_meta={missing}")
with (NORM / "lots_enriched.jsonl").open("w", encoding="utf-8") as f:
    for x in enriched:
        f.write(json.dumps(x, sort_keys=True) + "\n")

timed = [x for x in enriched if x["game_start_ts"]]
print(f"with game start={len(timed)}")
deltas = [(x["game_start_ts"] - x["ts"]) / 60 for x in timed]
deltas.sort()
def q(p): return deltas[int(p * (len(deltas) - 1))]
print(f"trade - game_start minutes: p5={q(.05):.0f} p10={q(.10):.0f} p25={q(.25):.0f} median={q(.5):.0f} p75={q(.75):.0f} p90={q(.9):.0f} p95={q(.95):.0f}")
print(f"pre-game (>0) lots={sum(1 for d in deltas if d>0)} ({sum(1 for d in deltas if d>0)/len(deltas):.1%})")
print(f"in-play (<=0) lots={sum(1 for d in deltas if d<=0)} ({sum(1 for d in deltas if d<=0)/len(deltas):.1%})")
print(f"within 30m after start: {sum(1 for d in deltas if -30<=d<=0)}")
print(f"within 3h after start: {sum(1 for d in deltas if -180<=d<=0)}")

print("\nby category:")
for cat in sorted({x["category"] for x in timed}):
    ss = [x for x in timed if x["category"] == cat]
    ds = [(x["game_start_ts"] - x["ts"]) / 60 for x in ss]
    if not ds:
        continue
    pre = sum(1 for d in ds if d > 0) / len(ds)
    cost = sum(x["usdc"] for x in ss)
    net = sum((x["shares"] if x["won"] else 0) - x["usdc"]/x["shares"]*0 for x in ss)  # placeholder
    print(f"  {cat:16s} n={len(ss):5d} pregame={pre:.1%} median_min={sorted(ds)[len(ds)//2]:>8.0f}")

print("\npre-game vs in-play economics (lot level):")
for label, pred in [("pre-game", lambda d: d > 0), ("in-play", lambda d: d <= 0)]:
    ss = []
    for x in timed:
        d = (x["game_start_ts"] - x["ts"]) / 60
        if pred(d):
            ss.append(x)
    cost = sum(x["usdc"] for x in ss)
    # lot net: payout = shares if won else 0; cost = usdc
    payout = sum(x["shares"] for x in ss if x["won"])
    net = payout - cost
    wins = sum(1 for x in ss if x["won"])
    print(f"  {label:9s} lots={len(ss):5d} cost={cost:>12,.0f} payout={payout:>12,.0f} net={net:>12,.0f} "
          f"roi={net/cost:>7.1%} lot_winrate={wins/len(ss):.3f}")

print("\nby size bucket and timing:")
for lo, hi in [(0, 10), (10, 50), (50, 250), (250, 1000), (1000, 10000), (10000, 1e9)]:
    ss = [x for x in timed if lo <= x["usdc"] < hi]
    if not ss:
        continue
    pre = sum(1 for x in ss if x["ts"] > x["game_start_ts"]) / len(ss)
    cost = sum(x["usdc"] for x in ss)
    net = sum(x["shares"] for x in ss if x["won"]) - cost
    print(f"  ${lo:>6,}-${hi:<9,.0f} n={len(ss):4d} pregame={pre:>6.1%} net={net:>12,.0f} roi={net/cost:>7.1%}")

# hour-of-day relative to game start for in-play
print("\nin-play delay minutes after start (<=0):")
after = sorted((x["ts"] - x["game_start_ts"]) / 60 for x in timed if x["ts"] >= x["game_start_ts"])
if after:
    print(f"  p10={after[int(.1*len(after))]:.0f} median={after[len(after)//2]:.0f} p90={after[int(.9*len(after))]:.0f} max={after[-1]:.0f}")

# sample earliest and latest entries
print("\nsample in-play lots:")
for x in sorted([x for x in timed if x["ts"] >= x["game_start_ts"]], key=lambda x: x["usdc"], reverse=True)[:10]:
    print(f"  start={datetime.datetime.fromtimestamp(x['game_start_ts'],UTC)} trade={datetime.datetime.fromtimestamp(x['ts'],UTC)} "
          f"delay_min={(x['ts']-x['game_start_ts'])/60:.0f} ${x['usdc']:,.0f} {x['title'][:50]}")
