"""Build one row per buy lot with its resolution outcome and timing."""
import collections
import datetime
import json
import re
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
D = lambda x: Decimal(str(x))
UTC = datetime.UTC
ROOT = Path(__file__).resolve().parent.parent
NORM = ROOT / "normalized"


def load(name):
    p = NORM / f"{name}.jsonl"
    return [json.loads(line) for line in p.open(encoding="utf-8")] if p.exists() else []


act = load("activity_all")
trades = [r for r in act if r["type"] == "TRADE"]
reds = [r for r in act if r["type"] == "REDEEM"]
openpos = load("positions_open")
lostpos = load("positions_redeemable_lost")
closedpos = load("positions_closed")

# token -> first redeem timestamp and total redeemed
red_info = {}
for r in reds:
    t = r["token_id"]
    x = red_info.setdefault(t, {"ts": r["timestamp"], "qty": D(0), "usdc": D(0)})
    x["ts"] = min(x["ts"], r["timestamp"])
    x["qty"] += D(r["size"]); x["usdc"] += D(r["usdc_size"])

# token -> position record (for resolution time / current price)
pos = {}
for p in openpos + lostpos + closedpos:
    pos[p["token_id"]] = p

# token totals
tot = collections.defaultdict(lambda: {"qty": D(0), "cost": D(0)})
for r in trades:
    tot[r["token_id"]]["qty"] += D(r["size"])
    tot[r["token_id"]]["cost"] += D(r["usdc_size"])


from classify import classify


now = int(datetime.datetime.now(UTC).timestamp())
lots = []
for r in trades:
    t = r["token_id"]
    p = pos.get(t, {})
    won = t in red_info
    if won:
        resolve_ts = red_info[t]["ts"]
    elif p.get("last_event_at"):
        resolve_ts = int(p["last_event_at"])
    else:
        # fall back to market date at end of day UTC
        m = re.search(r"(\d{4}-\d{2}-\d{2})", r.get("slug", ""))
        resolve_ts = int(datetime.datetime.fromisoformat(m.group(1) + "T23:59:59+00:00").timestamp()) if m else now
    current_price = float(p.get("current_price", 0.0)) if p else 0.0
    active = (not won) and bool(p.get("current_size", 0)) and float(p.get("current_size", 0)) > 0 and resolve_ts > now - 86400
    lots.append({
        "ts": r["timestamp"],
        "token_id": t,
        "condition_id": r["condition_id"],
        "title": r["title"],
        "slug": r["slug"],
        "event_slug": r["event_slug"],
        "outcome": r["outcome"],
        "price": float(r["price"]),
        "shares": float(r["size"]),
        "usdc": float(r["usdc_size"]),
        "fee": float(D(r["usdc_size"]) - D(r["size"]) * D(r["price"])),
        "won": won,
        "resolve_ts": int(resolve_ts),
        "current_price": current_price,
        "category": classify(r["title"], r["slug"], r["event_slug"]),
        "is_active": active,
    })

with (NORM / "lots.jsonl").open("w", encoding="utf-8") as f:
    for x in lots:
        f.write(json.dumps(x, sort_keys=True) + "\n")

print(f"lots={len(lots)}")
print(f"won lots={sum(1 for x in lots if x['won'])} lost={sum(1 for x in lots if not x['won'])}")
print(f"resolve_ts range {datetime.datetime.fromtimestamp(min(x['resolve_ts'] for x in lots),UTC)} .. {datetime.datetime.fromtimestamp(max(x['resolve_ts'] for x in lots),UTC)}")
print(f"active lots={sum(1 for x in lots if x['is_active'])}")
print("category counts:", collections.Counter(x["category"] for x in lots).most_common())
# resolution timing sanity: how many resolve before trade?
bad = [x for x in lots if x["resolve_ts"] < x["ts"]]
print(f"lots resolving before entry: {len(bad)}")
for x in bad[:5]:
    print("  ", datetime.datetime.fromtimestamp(x["ts"], UTC), "->", datetime.datetime.fromtimestamp(x["resolve_ts"], UTC), x["title"][:50])
