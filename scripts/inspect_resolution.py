#!/usr/bin/env python3
"""Inspect resolution-time assumptions for the early $20 bets."""
import datetime
import json

lots = [json.loads(line) for line in open("normalized/lots_enriched.jsonl", encoding="utf-8")]
UTC = datetime.UTC
for x in lots:
    if x["ts"] < 1793300000 and x["ts"] > 1793200000:  # Oct 28-29
        print(f"{datetime.datetime.fromtimestamp(x['ts'],UTC)} -> "
              f"{datetime.datetime.fromtimestamp(x['resolve_ts'],UTC)} "
              f"delta_h={(x['resolve_ts']-x['game_start_ts'])/3600:6.1f} "
              f"won={x['won']!s:5s} ${x['usdc']:7.2f} p={x['usdc']/x['shares']:.3f} "
              f"{x['title'][:60]}")

print("\nresolution delta hours by won/lost (game start -> resolve):")
for won in (True, False):
    ds = sorted((x["resolve_ts"] - x["game_start_ts"]) / 3600 for x in lots if x["won"] == won)
    print(f"  won={won}: n={len(ds)} p10={ds[int(.1*len(ds))]:.1f} median={ds[len(ds)//2]:.1f} "
          f"p90={ds[int(.9*len(ds))]:.1f} p99={ds[int(.99*len(ds))]:.1f} max={ds[-1]:.1f}")
