#!/usr/bin/env python3
"""Cluster bootstrap on the simulated $20 bets."""
import collections
import random

from simulator import load_lots, simulate, wallet_equity_fn

lots = load_lots()
weq = wallet_equity_fn(lots)
idx = {(x["ts"], x["title"]): x["event_slug"] for x in lots}


def boot(rows, label, B=6000):
    by = collections.defaultdict(list)
    for b in rows:
        by[b["event_slug"]].append(b)
    ev = list(by)
    rng = random.Random(1234)
    rois = []
    for _ in range(B):
        num = den = 0.0
        for _ in ev:
            for b in by[rng.choice(ev)]:
                num += b["net"]
                den += b["cost"]
        rois.append(num / den)
    rois.sort()
    k = int(.025 * B)
    roi = sum(b["net"] for b in rows) / sum(b["cost"] for b in rows)
    wr = sum(1 for b in rows if b["won"]) / len(rows)
    print(f"{label:24s} bets={len(rows):4d} clusters={len(ev):4d} ROI={roi:+.1%} "
          f"CI[{rois[k]:+.1%},{rois[-k]:+.1%}] winrate={wr:.1%}")


for cap in (10, 50, 250, None):
    sel = (lambda x, c=cap: x["pregame"] and x["usdc"] <= c) if cap else (lambda x: x["pregame"])
    r = simulate(lots, f"c{cap}", start=20.0, mode="min", wallet_equity_ts=weq, selection=sel)
    bets = [b for b in r.per_bet if b["net"] is not None]
    for b in bets:
        b["event_slug"] = idx.get((b["ts"], b["title"]), b["title"])
    boot(bets, f"sim ticket<=${cap if cap else 'all'}")
