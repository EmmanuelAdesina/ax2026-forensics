#!/usr/bin/env python3
"""Archive Gamma market metadata for every condition the wallet touched (resumable)."""
from __future__ import annotations

import hashlib
import json
import random
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw" / "gamma"
RAW.mkdir(parents=True, exist_ok=True)
NORM = ROOT / "normalized" / "markets.jsonl"
MANIFEST = ROOT / "raw" / "manifest.jsonl"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ax2026-forensics/1.0"
BASE = "https://gamma-api.polymarket.com/markets"


def fetch(url: str, retries: int = 14):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
            return json.loads(body), {
                "url": url, "http_status": 200, "fetched_at": datetime.now(timezone.utc).isoformat(),
                "content_sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
            }
        except urllib.error.HTTPError as e:
            wait = 30 if e.code == 429 else min(2 ** attempt, 30)
            print(f"  HTTP {e.code}, retry in {wait}s", flush=True)
            time.sleep(wait)
        except Exception as e:  # noqa: BLE001
            wait = min(2 ** attempt, 30) + random.random() * 2
            print(f"  {type(e).__name__}, retry {attempt+1}/{retries} in {wait:.0f}s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"failed: {url}")


def main():
    conditions = []
    seen = set()
    for line in (ROOT / "normalized" / "trades_all.jsonl").open(encoding="utf-8"):
        c = json.loads(line)["condition_id"]
        if c not in seen:
            seen.add(c)
            conditions.append(c)
    print(f"unique conditions: {len(conditions)}", flush=True)

    markets = {}
    B = 20
    page = 0
    for i in range(0, len(conditions), B):
        batch = conditions[i:i + B]
        for closed in ("false", "true"):
            page += 1
            raw = RAW / f"batch_{page:05d}_{closed}.json"
            if raw.exists():
                data = json.loads(raw.read_text(encoding="utf-8"))
            else:
                q = [("condition_ids", c) for c in batch] + [("closed", closed), ("limit", "100")]
                url = f"{BASE}?{urllib.parse.urlencode(q)}"
                data, meta = fetch(url)
                raw.write_text(json.dumps(data, indent=1), encoding="utf-8")
                with MANIFEST.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({**meta, "dataset": "gamma_markets", "batch": page, "requested": len(batch),
                                        "returned": len(data), "closed": closed,
                                        "raw_file": str(raw.relative_to(ROOT))}, sort_keys=True) + "\n")
            for m in data:
                markets[m["conditionId"]] = m
            print(f"batch {page} closed={closed}: requested {len(batch)} returned {len(data)} (total {len(markets)})", flush=True)
            time.sleep(0.2)

    with NORM.open("w", encoding="utf-8") as f:
        for c, m in markets.items():
            ev = (m.get("events") or [{}])[0]
            keep = {
                "condition_id": c,
                "question": m.get("question"),
                "slug": m.get("slug"),
                "event_start_time": m.get("eventStartTime"),
                "game_start_time": m.get("gameStartTime"),
                "start_date": m.get("startDate"),
                "end_date": m.get("endDate"),
                "closed_time": m.get("closedTime"),
                "outcomes": m.get("outcomes"),
                "outcome_prices": m.get("outcomePrices"),
                "closed": m.get("closed"),
                "active": m.get("active"),
                "archived": m.get("archived"),
                "order_min_size": m.get("orderMinSize"),
                "tick_size": m.get("orderPriceMinTickSize"),
                "fees_enabled": m.get("feesEnabled"),
                "fee_schedule": m.get("feeSchedule"),
                "neg_risk": m.get("negRisk"),
                "sports_market_type": m.get("sportsMarketType"),
                "volume": m.get("volumeNum"),
                "liquidity": m.get("liquidityNum"),
                "uma_status": m.get("umaResolutionStatuses"),
                "event": ev.get("slug"),
                "event_title": ev.get("title"),
                "event_tags": [t.get("label") for t in (ev.get("tags") or [])],
            }
            f.write(json.dumps(keep, sort_keys=True) + "\n")
    missing = [c for c in conditions if c not in markets]
    print(f"archived {len(markets)}/{len(conditions)}; missing {len(missing)}", flush=True)
    (ROOT / "normalized" / "markets_missing.json").write_text(json.dumps(missing, indent=1))


if __name__ == "__main__":
    main()
