import collections
import datetime
import json
import re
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

inv = {}
for r in sorted(trades, key=lambda x: x["timestamp"]):
    t = r["token_id"]
    s = inv.setdefault(t, {"qty": D(0), "cost": D(0), "payout": D(0), "redeem": D(0), "n": 0,
                           "first": r["timestamp"], "title": r["title"], "outcome": r["outcome"],
                           "condition": r["condition_id"], "event": r["event_slug"], "slug": r["slug"],
                           "prices": []})
    s["qty"] += D(r["size"]); s["cost"] += D(r["usdc_size"]); s["n"] += 1
    s["prices"].append(float(r["price"]))
for r in reds:
    s = inv[r["token_id"]]
    s["redeem"] += D(r["size"]); s["payout"] += D(r["usdc_size"])
for s in inv.values():
    s["net"] = s["payout"] - s["cost"]
    s["won"] = s["redeem"] > 0
    s["avgp"] = float(s["cost"] / s["qty"])


def classify(r):
    text = f"{r['title']} {r['slug']} {r['event']}".lower()
    rules = [
        ("esports_cs2", ["counter-strike", "cs2", "csgo"]),
        ("esports_dota", ["dota 2", "dota2"]),
        ("esports_lol", ["league of legends", "lol-", "lck", "lec", "lpl"]),
        ("esports_valorant", ["valorant"]),
        ("sports_nfl", ["nfl-", "nfl ", "touchdown", "quarterback"]),
        ("sports_nba", ["nba-", "nba ", "lakers", "celtics", "knicks", "76ers", "trail blazers", "thunder", "nuggets", "bucks"]),
        ("sports_nhl", ["nhl-", "nhl ", "panthers", "bruins", "wild", "senators", "jets", "rangers", "maple leafs"]),
        ("sports_mlb", ["mlb-", "mlb ", "yankees", "dodgers", "red sox"]),
        ("sports_soccer", ["fc ", " vs. ", "epl-", "ucl-", "laliga", "seriea", "bundesliga", "ligue", "mls-", "eredivisie", "primeira", "super lig", "copa", "libertadores", "champions league", "premier league"]),
        ("sports_tennis", ["atp", "wta", "masters", "grand slam", "vs learner", "vs "]),
        ("sports_ufc_boxing", ["ufc", "boxing", "fight", "round "]),
        ("sports_cricket", ["cricket", "test match", "odi", "t20"]),
        ("sports_golf", ["golf", "pga", "masters tournament"]),
        ("sports_f1", ["formula 1", "f1 ", "grand prix"]),
        ("crypto", ["bitcoin", "btc", "ethereum", "eth ", "solana", "crypto", "xrp", "doge"]),
        ("politics", ["election", "president", "senate", "congress", "trump", "biden", "government", "minister", "parliament"]),
        ("economics", ["fed ", "interest rate", "cpi", "inflation", "gdp", "recession"]),
        ("entertainment", ["oscar", "movie", "album", "grammy", "box office", "celebrity"]),
    ]
    for cat, keys in rules:
        if any(k in text for k in keys):
            return cat
    return "other"


for s in inv.values():
    s["cat"] = classify(s)

agg = collections.defaultdict(lambda: {"n": 0, "won": 0, "cost": D(0), "net": D(0), "qty": D(0)})
for s in inv.values():
    a = agg[s["cat"]]
    a["n"] += 1; a["won"] += 1 if s["won"] else 0; a["cost"] += s["cost"]; a["net"] += s["net"]; a["qty"] += s["qty"]
print("category performance (token level, net of fees):")
for cat, a in sorted(agg.items(), key=lambda kv: float(kv[1]["net"]), reverse=True):
    print(f"  {cat:22s} n={a['n']:5d} wr={a['won']/a['n']:.3f} cost={float(a['cost']):>12,.0f} net={float(a['net']):>12,.0f} "
          f"roi={float(a['net']/a['cost']) if a['cost'] else 0:>7.1%}")

# ---- timing ----
print("\nfill count / notional by UTC hour:")
hours = collections.defaultdict(lambda: [0, D(0)])
for r in trades:
    h = datetime.datetime.fromtimestamp(r["timestamp"], UTC).hour
    hours[h][0] += 1; hours[h][1] += D(r["usdc_size"])
for h in range(24):
    n, v = hours[h]
    print(f"  {h:02d}:00  fills={n:4d} notional={float(v):>11,.0f}")

print("\nby weekday:")
wd = collections.defaultdict(lambda: [0, D(0)])
for r in trades:
    d = datetime.datetime.fromtimestamp(r["timestamp"], UTC).strftime("%a")
    wd[d][0] += 1; wd[d][1] += D(r["usdc_size"])
for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
    n, v = wd[d]
    print(f"  {d} fills={n:4d} notional={float(v):>12,.0f}")

# ---- slug date vs trade date ----
def slugdate(slug):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", slug or "")
    return m.group(1) if m else None

same = collections.Counter()
lags = []
for r in trades:
    sd = slugdate(r["slug"])
    if not sd:
        continue
    td = datetime.datetime.fromtimestamp(r["timestamp"], UTC).date()
    lag = (td - datetime.date.fromisoformat(sd)).days
    same["same_day" if lag == 0 else ("before" if lag < 0 else "after")] += 1
    lags.append(lag)
print(f"\nslug-date vs trade-date: {dict(same)}")
lags.sort()
if lags:
    print(f"  lag days quantiles: p10={lags[int(.1*len(lags))]} median={lags[len(lags)//2]} p90={lags[int(.9*len(lags))]}")

# ---- top events by count ----
ev = collections.Counter(s["event"] for s in inv.values())
print("\ntop events by token count:", ev.most_common(15))
