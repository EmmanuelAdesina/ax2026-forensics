import json
import urllib.request

RPC = "https://polygon.drpc.org"
TX = "0x6f91b5806f"  # placeholder


def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read())


rows = [json.loads(line) for line in open("normalized/trades_all.jsonl", encoding="utf-8")]
tx = rows[0]["transaction_hash"]
r = rpc("eth_getTransactionReceipt", [tx])["result"]
print("tx", tx, "status", r["status"], "logs", len(r["logs"]), "to", r["to"])
for i, log in enumerate(r["logs"]):
    print(i, "addr", log["address"], "topics", log["topics"][:4], "data", log["data"][:200])
print("tx details:")
t = rpc("eth_getTransactionByHash", [tx])["result"]
print({k: t[k] for k in ["from", "to", "value", "input"]})
print("input selector", t["input"][:10])
