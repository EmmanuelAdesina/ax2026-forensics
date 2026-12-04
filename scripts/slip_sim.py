#!/usr/bin/env python3
"""Slippage sensitivity for the <= $50 min-ticket strategy at $20."""
from simulator import load_lots, simulate, wallet_equity_fn

lots = load_lots()
weq = wallet_equity_fn(lots)

for cap in (50, None):
    print(f"\n=== wallet ticket <= ${cap if cap else 'all'}, pre-game, $20 min-ticket ===")
    for slip in (0.0, 0.005, 0.01, 0.02, 0.03, 0.05):
        sel = (lambda x, c=cap: x["pregame"] and x["usdc"] <= c) if cap else (lambda x: x["pregame"])
        r = simulate(lots, f"slip{slip}", start=20.0, mode="min", slip=slip,
                     wallet_equity_ts=weq, selection=sel)
        d = r.as_dict()
        bets = [b for b in r.per_bet if b["net"] is not None]
        roi = sum(b["net"] for b in bets) / sum(b["cost"] for b in bets) if bets else 0
        print(f"  slip={slip:.3f}: bets={d['bets']:4d} equity=${d['equity']:>8,.2f} "
              f"roi={d['roi']:>9.1%} mdd={d['max_drawdown']:>6.1%} bet_roi={roi:+.1%}")
