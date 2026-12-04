import json
import random
from pathlib import Path

from simulator import load_lots, simulate, wallet_equity_fn, END_TS

lots = load_lots()
weq = wallet_equity_fn(lots)
scenarios = []


def add(name, **kw):
    sel = kw.pop("selection", None)
    r = simulate(lots, name, wallet_equity_ts=weq, selection=sel, **kw)
    scenarios.append(r)
    d = r.as_dict()
    print(f"\n{name}")
    print(f"  bets={d['bets']} wins={d['wins']} losses={d['losses']} winrate={d['win_rate']:.3f}")
    print(f"  final_cash={d['final_cash']:.2f} open_value={d['open_value']:.2f} equity={d['equity']:.2f} roi={d['roi']:+.1%}")
    print(f"  skipped_capital={d['skipped_capital']} skipped_min={d['skipped_min']} skipped_resolved={d['skipped_resolved']}")
    print(f"  maxDD={d['max_drawdown']:.1%} peak_exposure=${d['peak_exposure']:.2f} time_locked={d['time_locked']:.1%} avg_pos={d['avg_positions']:.2f}")
    return r


print("=== A. exact behavioral scaling ===")
add("A_exact", mode="exact")

print("\n=== B/C. copy all signals at minimum / $5 ===")
add("B_min_all", mode="min")
add("C_fixed5_all", mode="fixed", fixed=5.0)

print("\n=== D/E/F. pre-game, capped positions ===")
add("D_fixed5_pregame_max4", mode="fixed", fixed=5.0, max_positions=4,
    selection=lambda x: x["pregame"])
add("E_fixed5_pregame_leagues_max4", mode="fixed", fixed=5.0, max_positions=4,
    selection=lambda x: x["pregame"] and x["category"] in {"NFL", "NHL", "Soccer", "College Football"})
add("F_fixed5_pregame_leagues_pband_max4", mode="fixed", fixed=5.0, max_positions=4,
    selection=lambda x: x["pregame"] and x["category"] in {"NFL", "NHL", "Soccer", "College Football"}
    and 0.40 <= x["entry_price"] <= 0.70)
add("G_fixed5_conviction_max3", mode="fixed", fixed=5.0, max_positions=3,
    selection=lambda x: x["pregame"] and x["category"] in {"NFL", "NHL", "Soccer", "College Football"}
    and 0.40 <= x["entry_price"] <= 0.70 and x["usdc"] >= 250)

print("\n=== H. out-of-sample test period only (from 2026-11-23) ===")
cut = 1795300000
add("H_test_fixed5", mode="fixed", fixed=5.0, max_positions=4,
    selection=lambda x: x["pregame"] and x["ts"] >= cut
    and x["category"] in {"NFL", "NHL", "Soccer", "College Football"}
    and 0.40 <= x["entry_price"] <= 0.70)

print("\n=== I. random benchmark, same period/universe ===")
rng = random.Random(2026)
pool = [x for x in lots if x["pregame"] and x["ts"] >= cut
        and x["category"] in {"NFL", "NHL", "Soccer", "College Football"}
        and 0.40 <= x["entry_price"] <= 0.70]
n_target = 20
for k in range(5):
    pick = set(id(x) for x in rng.sample(pool, min(n_target, len(pool))))
    add(f"I_random_{k}", mode="fixed", fixed=5.0, max_positions=4,
        selection=lambda x, pick=pick: id(x) in pick)

print("\n=== J. delay/slippage sensitivity (strategy F) ===")
for delay in (0, 30, 120, 300):
    for slip in (0.0, 0.01, 0.02, 0.05):
        add(f"J_d{delay}_s{slip}", mode="fixed", fixed=5.0, max_positions=4, delay_s=delay, slip=slip,
            selection=lambda x: x["pregame"] and x["category"] in {"NFL", "NHL", "Soccer", "College Football"}
            and 0.40 <= x["entry_price"] <= 0.70)

Path("raw/sim_results.json").write_text(json.dumps([s.as_dict() | {"per_bet": s.per_bet} for s in scenarios], indent=1, default=str))
print("\nsaved raw/sim_results.json")
