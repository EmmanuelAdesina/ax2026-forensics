#!/usr/bin/env python3
"""Event-driven $20 execution simulator for the ax2026 strategy."""
from __future__ import annotations

import argparse
import collections
import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NORM = ROOT / "normalized"
END_TS = 1796341845  # 2026-12-03 23:50:45 UTC, last observed activity


def load_lots():
    rows = [json.loads(line) for line in (NORM / "lots_enriched.jsonl").open(encoding="utf-8")]
    for x in rows:
        x["pregame"] = x["ts"] < x["game_start_ts"]
        # `usdc` is all-in cost (price + fee); use raw execution price so the
        # fee is applied exactly once by the simulator.
        x["entry_price"] = float(x["price"]) if x.get("price") else x["usdc"] / x["shares"]
        x["all_in_price"] = x["usdc"] / x["shares"] if x["shares"] else 0.0
        x["fee_rate"] = float((x.get("fee_schedule") or {}).get("rate") or 0.05)
        # A copier redeems at market resolution (~4h after game start), not when
        # the wallet batch-redeemed (which can be up to 18 days later). Using the
        # wallet's redemption time would lock the copier's capital and distort
        # signal selection.
        if x["won"]:
            base = x["game_start_ts"] + 4 * 3600
            x["resolve_ts_eff"] = max(x["ts"] + 1800, min(x["resolve_ts"], base))
        else:
            x["resolve_ts_eff"] = x["resolve_ts"]
        # synthetic resolution at end for still-active positions
        if x["resolve_ts"] > END_TS:
            x["resolve_ts_eff"] = END_TS
            x["payout_mult"] = max(0.0, x["current_price"])
            x["synthetic_end"] = True
        else:
            x["payout_mult"] = 1.0 if x["won"] else 0.0
            x["synthetic_end"] = False
    return rows


@dataclass
class Result:
    name: str
    start: float
    bets: int = 0
    wins: int = 0
    losses: int = 0
    skipped_capital: int = 0
    skipped_min: int = 0
    skipped_resolved: int = 0
    final_cash: float = 0.0
    open_cost: float = 0.0
    open_value: float = 0.0
    equity: float = 0.0
    max_drawdown: float = 0.0
    peak_exposure: float = 0.0
    time_locked: float = 0.0
    avg_positions: float = 0.0
    longest_loss_streak: int = 0
    per_bet: list = field(default_factory=list)

    def as_dict(self):
        d = self.__dict__.copy()
        d.pop("per_bet", None)
        d["roi"] = (self.equity / self.start - 1) if self.start else 0.0
        d["win_rate"] = self.wins / self.bets if self.bets else 0.0
        d["return_on_turnover"] = (self.equity - self.start) / max(1e-9, sum(b["cost"] for b in self.per_bet))
        return d


def simulate(lots, name, start=20.0, mode="min", fixed=5.0, fraction=0.05,
             delay_s=0, slip=0.0, max_positions=999, selection=None, wallet_equity_ts=None):
    """mode: min (5 shares), fixed ($), fraction (of equity), exact (scale wallet trade)."""
    selected = [x for x in lots if (selection is None or selection(x))]
    selected.sort(key=lambda x: x["ts"])
    events = []
    for i, x in enumerate(selected):
        events.append((x["ts"] + delay_s, 1, i, x))
        events.append((x["resolve_ts_eff"], 0, i, x))
    events.sort(key=lambda e: (e[0], e[1]))  # resolutions before buys at same timestamp

    res = Result(name=name, start=start)
    cash = start
    open_lots = []
    equity_curve = []
    last_event_ts = selected[0]["ts"] if selected else END_TS
    loss_streak = 0
    locked_time = 0.0
    total_time = 0.0
    pos_samples = []

    for ts, kind, idx, x in events:
        # mark time
        dt = max(0, ts - last_event_ts)
        total_time += dt
        if open_lots:
            locked_time += dt
        last_event_ts = ts

        if kind == 0:
            # resolution of our position, if any
            pos = next((p for p in open_lots if p["idx"] == idx), None)
            if pos is None:
                continue
            payout = pos["shares"] * x["payout_mult"]
            cash += payout
            open_lots.remove(pos)
            for b in res.per_bet:
                if b["idx"] == idx:
                    b["payout"] = payout
                    b["net"] = payout - b["cost"]
                    b["won"] = payout > 0
                    break
            if payout > 0:
                res.wins += 1
                loss_streak = 0
            else:
                res.losses += 1
                loss_streak += 1
                res.longest_loss_streak = max(res.longest_loss_streak, loss_streak)
        else:
            if x["resolve_ts_eff"] <= ts:
                res.skipped_resolved += 1
                continue
            p = min(0.999, x["entry_price"] + slip)
            if p <= 0:
                continue
            min_shares = 5.0
            if mode == "min":
                target = min_shares * p
            elif mode == "fixed":
                target = fixed
            elif mode == "fraction":
                eq = cash + sum(q["shares"] * q["entry_price"] for q in open_lots)
                target = max(min_shares * p, fraction * eq)
            elif mode == "exact":
                eq = wallet_equity_ts(x["ts"]) if wallet_equity_ts else 5000.0
                target = max(0.0, x["usdc"] * (start / max(eq, 1.0)))
            else:
                raise ValueError(mode)
            # In minimum mode the order is exactly 5 shares. Computing it as
            # (5 * p) / p can round to 4.999999999 and wrongly skip the signal.
            shares = min_shares if mode == "min" else target / p
            if shares + 1e-9 < min_shares:
                res.skipped_min += 1
                continue
            # fee per share
            fee_ps = x["fee_rate"] * p * (1 - p)
            affordable = cash / (p + fee_ps)
            if affordable < min_shares:
                res.skipped_capital += 1
                continue
            shares = min(shares, affordable)
            # round down to 2 decimals
            shares = math.floor(shares * 100) / 100
            if shares + 1e-9 < min_shares:
                res.skipped_capital += 1
                continue
            if len(open_lots) >= max_positions:
                res.skipped_capital += 1
                continue
            cost = shares * p
            fee = shares * fee_ps
            if cost + fee > cash + 1e-9:
                res.skipped_capital += 1
                continue
            cash -= cost + fee
            res.bets += 1
            open_lots.append({"idx": idx, "shares": shares, "entry_price": p, "cost": cost + fee,
                              "fee": fee, "open_ts": ts, "token": x["token_id"], "title": x["title"],
                              "category": x["category"], "wallet_usdc": x["usdc"]})
            res.per_bet.append({"idx": idx, "ts": ts, "title": x["title"], "category": x["category"],
                                "shares": shares, "price": p, "cost": cost + fee, "fee": fee,
                                "wallet_usdc": x["usdc"], "payout": 0.0, "net": None, "won": None})
        # equity mark: cash + open positions at cost (conservative)
        eq = cash + sum(q["shares"] * q["entry_price"] for q in open_lots)
        equity_curve.append((ts, eq, cash, len(open_lots)))
        pos_samples.append(len(open_lots))

    # final open value at mark
    open_cost = sum(q["cost"] for q in open_lots)
    open_value = sum(q["shares"] * next(x["current_price"] for x in selected if x["token_id"] == q["token"]) for q in open_lots) if open_lots else 0.0
    for q in open_lots:
        cp = next(x["current_price"] for x in selected if x["token_id"] == q["token"])
        for b in res.per_bet:
            if b["idx"] == q["idx"]:
                b["payout"] = q["shares"] * cp
                b["net"] = b["payout"] - b["cost"]
                b["won"] = b["payout"] > 0
                break
    res.final_cash = cash
    res.open_cost = open_cost
    res.open_value = open_value
    res.equity = cash + open_value
    # max drawdown on conservative equity curve
    peak = start
    mdd = 0.0
    for _, eq, _, _ in equity_curve:
        peak = max(peak, eq)
        mdd = max(mdd, (peak - eq) / peak if peak else 0)
    res.max_drawdown = mdd
    res.peak_exposure = max((sum(q["shares"] * q["entry_price"] for q in open_lots) for _ in [0]), default=0)
    # peak exposure recompute from per-bet timeline
    peak_exp = 0.0
    # approximate: track max concurrent cost from equity curve cash
    for ts, eq, c, n in equity_curve:
        peak_exp = max(peak_exp, max(0.0, eq - c))
    res.peak_exposure = peak_exp
    res.time_locked = locked_time / total_time if total_time else 0
    res.avg_positions = sum(pos_samples) / len(pos_samples) if pos_samples else 0
    return res


def wallet_equity_fn(lots):
    # stepwise lower bound: $5k before the 2026-11-19 deposit, $500k after
    deposit_ts = 1795100000
    def f(ts):
        return 5000.0 if ts < deposit_ts else 500000.0
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="min")
    ap.add_argument("--fixed", type=float, default=5.0)
    ap.add_argument("--fraction", type=float, default=0.05)
    ap.add_argument("--delay", type=int, default=0)
    ap.add_argument("--slip", type=float, default=0.0)
    ap.add_argument("--maxpos", type=int, default=999)
    ap.add_argument("--start", type=float, default=20.0)
    ap.add_argument("--pregame", action="store_true")
    ap.add_argument("--categories", default="")
    ap.add_argument("--pmin", type=float, default=0.0)
    ap.add_argument("--pmax", type=float, default=1.0)
    ap.add_argument("--since", type=int, default=0)
    ap.add_argument("--until", type=int, default=END_TS)
    ap.add_argument("--minwallet", type=float, default=0.0)
    args = ap.parse_args()

    lots = load_lots()
    cats = set(args.categories.split(",")) if args.categories else None
    def sel(x):
        if args.pregame and not x["pregame"]:
            return False
        if cats and x["category"] not in cats:
            return False
        if not (args.pmin <= x["entry_price"] <= args.pmax):
            return False
        if not (args.since <= x["ts"] <= args.until):
            return False
        if x["usdc"] < args.minwallet:
            return False
        return True
    r = simulate(lots, "cli", start=args.start, mode=args.mode, fixed=args.fixed, fraction=args.fraction,
                 delay_s=args.delay, slip=args.slip, max_positions=args.maxpos, selection=sel,
                 wallet_equity_ts=wallet_equity_fn(lots))
    print(json.dumps(r.as_dict(), indent=2, default=str))


if __name__ == "__main__":
    main()
