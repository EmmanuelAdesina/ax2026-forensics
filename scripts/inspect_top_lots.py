import json
from pathlib import Path

lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
for x in lots:
    x["pregame"] = x["ts"] < x["game_start_ts"]
    x["entry_price"] = x["usdc"] / x["shares"] if x["shares"] else 0
lots.sort(key=lambda x: x["usdc"], reverse=True)
print("top 25 lots by notional:")
for x in lots[:25]:
    print(f"${x['usdc']:>11,.0f} {x['category']:10s} pre={x['pregame']!s:5s} won={x['won']!s:5s} "
          f"p={x['entry_price']:.3f} {x['title'][:55]} | {x['outcome']}")

print("\nPanthers lots:")
for x in lots:
    if "Panthers vs. Buccaneers" in x["title"]:
        print(f"${x['usdc']:>11,.0f} cat={x['category']} pre={x['pregame']} won={x['won']} p={x['entry_price']:.3f} "
              f"ts={x['ts']} start={x['game_start_ts']} {x['condition_id'][:10]}")
