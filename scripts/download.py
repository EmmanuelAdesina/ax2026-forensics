#!/usr/bin/env python3
"""
ax2026 forensic data archiver.

Read-only acquisition from Polymarket's official v2 Data API.
Every page is stored verbatim, hashed, and logged with its query parameters.
No private credentials, no order submission.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WALLET = "0xaa6c296af0ceea224b56fb7ee1e9cab1ccabe2d0"
BASE = "https://data-api.polymarket.com"
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
PAGES = RAW / "pages"
NORM = ROOT / "normalized"
MANIFEST = RAW / "manifest.jsonl"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ax2026-forensics/1.0"
SCHEMA_VERSION = "data-api-v2/2026-12-04"

for d in (PAGES, NORM):
    d.mkdir(parents=True, exist_ok=True)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch(url: str, retries: int = 6) -> tuple[dict, dict]:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
                status = r.status
                headers = dict(r.headers)
            obj = json.loads(body.decode("utf-8"))
            meta = {
                "url": url,
                "http_status": status,
                "fetched_at": utcnow(),
                "content_sha256": sha256_bytes(body),
                "bytes": len(body),
                "schema_version": SCHEMA_VERSION,
                "etag": headers.get("ETag"),
                "date": headers.get("Date"),
            }
            return obj, meta
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionResetError, OSError) as e:
            last_err = e
            sleep = min(2 ** attempt, 30)
            print(f"  retry {attempt+1}/{retries} in {sleep}s: {e}", file=sys.stderr)
            time.sleep(sleep)
    raise RuntimeError(f"failed after {retries}: {url}: {last_err}")


def log_manifest(rec: dict) -> None:
    with MANIFEST.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def paginate(name: str, path: str, params: dict, max_pages: int = 200) -> list[dict]:
    """Follow next_cursor until exhausted. Persist each raw page + manifest row."""
    out_dir = PAGES / name
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    cursor = None
    seen_cursors: set[str] = set()
    page_no = 0
    total_declared = None
    while page_no < max_pages:
        q = dict(params)
        q["limit"] = params.get("limit", 1000)
        if cursor:
            q["cursor"] = cursor
        url = f"{BASE}{path}?{urllib.parse.urlencode(q, doseq=True)}"
        obj, meta = fetch(url)
        page_no += 1
        raw_path = out_dir / f"page_{page_no:04d}.json"
        raw_path.write_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())
        data = obj.get("data", [])
        if isinstance(data, dict):
            data = [data]
        pag = obj.get("pagination") or {}
        rec = {
            **meta,
            "endpoint": path,
            "dataset": name,
            "page": page_no,
            "record_count": len(data),
            "raw_file": str(raw_path.relative_to(ROOT)),
            "query_params": {k: v for k, v in q.items() if k != "cursor"},
            "cursor_in": cursor,
            "cursor_out": pag.get("next_cursor"),
            "has_more": pag.get("has_more"),
            "total_declared": pag.get("total") or pag.get("total_count"),
        }
        log_manifest(rec)
        if total_declared is None:
            total_declared = rec["total_declared"]
        rows.extend(data)
        print(f"[{name}] page {page_no}: {len(data)} rows, has_more={pag.get('has_more')}")
        nxt = pag.get("next_cursor")
        if not pag.get("has_more") or not nxt:
            break
        if nxt in seen_cursors:
            print(f"[{name}] cursor cycle detected, stopping", file=sys.stderr)
            break
        seen_cursors.add(nxt)
        cursor = nxt
        time.sleep(0.35)
    # normalized jsonl
    with (NORM / f"{name}.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    summary = {
        "dataset": name,
        "path": path,
        "params": params,
        "pages": page_no,
        "records": len(rows),
        "total_declared": total_declared,
        "completed_at": utcnow(),
        "normalized_file": f"normalized/{name}.jsonl",
    }
    log_manifest({"summary": summary})
    print(f"[{name}] DONE {len(rows)} rows in {page_no} pages")
    return rows


def main() -> None:
    targets = [
        ("activity_all", "/v2/activity", {"user": WALLET, "start": 1, "exclude_deposits_withdrawals": "false"}),
        ("trades_all", "/v2/trades", {"user": WALLET, "start": 1, "taker_only": "false"}),
        ("trades_taker", "/v2/trades", {"user": WALLET, "start": 1, "taker_only": "true"}),
        ("positions_open", "/v2/positions", {"user": WALLET, "status": "OPEN", "limit": 250}),
        ("positions_closed", "/v2/positions", {"user": WALLET, "status": "CLOSED", "sort_by": "REALIZED_PNL", "sort_direction": "DESC", "limit": 250}),
        ("positions_redeemable", "/v2/positions", {"user": WALLET, "status": "REDEEMABLE", "limit": 250}),
        ("positions_redeemable_lost", "/v2/positions", {"user": WALLET, "status": "REDEEMABLE_LOST", "limit": 250}),
    ]
    for name, path, params in targets:
        if (NORM / f"{name}.jsonl").exists() and not os.environ.get("FORCE"):
            print(f"=== {name} === already archived, skipping (set FORCE=1 to refresh)")
            continue
        print(f"=== {name} ===")
        paginate(name, path, params)

    # single-object endpoints
    for name, path, params in [
        ("user_stats", "/v2/user-stats", {"user": WALLET}),
        ("value", "/v2/value", {"user": WALLET}),
        ("user_pnl_max_daily", "/v2/user-pnl", {"user": WALLET, "interval": "max", "fidelity": "1d"}),
        ("user_volume", "/v2/user-volume", {"user": WALLET}),
        ("leaderboard_month", "/v2/leaderboard", {"time_period": "month", "user": WALLET}),
        ("leaderboard_week", "/v2/leaderboard", {"time_period": "week", "user": WALLET}),
        ("leaderboard_day", "/v2/leaderboard", {"time_period": "day", "user": WALLET}),
        ("leaderboard_all", "/v2/leaderboard", {"time_period": "all", "user": WALLET}),
    ]:
        url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
        obj, meta = fetch(url)
        (RAW / f"{name}.json").write_bytes(json.dumps(obj, indent=2, sort_keys=True).encode())
        log_manifest({**meta, "dataset": name, "endpoint": path, "query_params": params, "raw_file": f"raw/{name}.json"})
        print(f"[{name}] saved")


if __name__ == "__main__":
    main()
