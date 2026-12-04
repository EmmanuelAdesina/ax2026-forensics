import collections
import datetime
import json
from pathlib import Path

for name in ["activity_all", "trades_all", "trades_taker"]:
    p = Path("normalized") / f"{name}.jsonl"
    rows = [json.loads(line) for line in p.open(encoding="utf-8")]
    print(f"\n=== {name}: {len(rows)} rows ===")
    keys = collections.Counter()
    for r in rows:
        keys.update(r.keys())
    print("keys:", dict(keys))
    print("first ts", datetime.datetime.fromtimestamp(min(r["timestamp"] for r in rows), datetime.UTC))
    print("last  ts", datetime.datetime.fromtimestamp(max(r["timestamp"] for r in rows), datetime.UTC))
    if name.startswith("activity"):
        print("types:", collections.Counter(r["type"] for r in rows))
        print("unique tx:", len({r.get("transaction_hash") for r in rows}))
        print("unique markets:", len({r["condition_id"] for r in rows}))
    else:
        print("sides:", collections.Counter(r["side"] for r in rows))
        print("unique tx:", len({r.get("transaction_hash") for r in rows}))
        print("unique markets:", len({r["condition_id"] for r in rows}))
