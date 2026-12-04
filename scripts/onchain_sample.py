import json
import random
import time
import urllib.request
from pathlib import Path

RPC = "https://polygon.drpc.org"
WALLET = "0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0".lower()
EXCHANGES = {
    "0x4bfb41d5b3570defd03c39a9a4d8de6bd8b8982e": "CTFExchange",
    "0xc5d563a36ae78145c45a50134d48a1215220f80a": "NegRiskCtfExchange",
}


def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for attempt in range(6):
        try:
            req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            print("  rpc retry", e)
            time.sleep(2 ** attempt)
    raise RuntimeError("rpc failed")


trades = [json.loads(line) for line in Path("normalized/trades_all.jsonl").open(encoding="utf-8")]
random.seed(7)
sample = random.sample(trades, 40)
results = []
for i, t in enumerate(sample):
    tx = t["transaction_hash"]
    rec = rpc("eth_getTransactionReceipt", [tx])
    r = rec.get("result")
    if not r:
        print(i, tx, "NO RECEIPT", rec.get("error"))
        continue
    roles = []
    for log in r["logs"]:
        addr = log["address"].lower()
        if addr not in EXCHANGES:
            continue
        topics = log["topics"]
        if len(topics) >= 4:
            maker = "0x" + topics[2][-40:]
            taker = "0x" + topics[3][-40:]
            role = "MAKER" if maker == WALLET else ("TAKER" if taker == WALLET else "OTHER")
            if role != "OTHER":
                roles.append((EXCHANGES[addr], role, maker == WALLET, taker == WALLET))
    results.append((tx, roles, t["side"], t["title"]))
    print(f"{i:02d} {tx[:12]} side={t['side']} roles={roles} {t['title'][:40]}")
    time.sleep(0.15)

from collections import Counter
c = Counter()
for tx, roles, side, title in results:
    if not roles:
        c["NO_MATCH"] += 1
    for ex, role, m, tk in roles:
        c[role] += 1
print("\nSUMMARY", dict(c), "tx sampled", len(results))
Path("raw/onchain_role_sample.json").write_text(json.dumps(results, indent=1))
