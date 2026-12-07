# Часть D, первая половина: оценка политики "hit ниже 20" тремя методами
# Запуск: python fixed_policy.py

import csv
import os

from blackjack_env import make_env, play_game
from learners import (fixed_policy, learn_model, model_evaluation,
                      mc_process_game, mc_values, td_update)

SEEDS = [11, 22, 33]
N_GAMES = 10_000
CHECKPOINTS = [100, 1_000, 10_000]
TOL = 0.000001
MAX_SWEEPS = 10_000
OUT_DIR = os.path.join("outputs", "fixed-policy")


# Собираем игры один раз и сохраняем лог
def collect_games(seed):
    env = make_env()
    games = []
    cutoffs = 0
    for g in range(N_GAMES):
        first_seed = seed if g == 0 else None
        transitions, _, cut = play_game(env, fixed_policy, seed=first_seed)
        if cut:
            cutoffs += 1
        games.append((transitions, cut))
    env.close()

    path = os.path.join(OUT_DIR, f"games-seed{seed}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["seed", "game", "step", "player_sum", "dealer_showing",
                    "usable_ace", "action", "reward", "next_obs", "terminal"])
        for g, (transitions, cut) in enumerate(games, 1):
            for step, (s, a, s2, r) in enumerate(transitions, 1):
                nxt = s2 if s2 == "END" else f"{s2[0]}-{s2[1]}-{s2[2]}"
                w.writerow([seed, g, step, s[0], s[1], s[2], a, r, nxt, s2 == "END"])
    return games, cutoffs


def fmt(v):
    return "—" if v is None else f"{v:+.2f}"


# Таблица: строки = сумма игрока, столбцы = карта дилера, отдельно по ace
def grid(values, ace, kind):
    head = "| sum \\ dealer | " + " | ".join(str(d) for d in range(1, 11)) + " |"
    lines = [head, "|" + "---|" * 11]
    for p in range(4, 22):
        cells = []
        for d in range(1, 11):
            v = values.get((p, d, ace))
            if kind == "count":
                cells.append(str(v) if v else "0")
            else:
                cells.append(fmt(v))
        lines.append(f"| {p} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def run_seed(seed, summary):
    games, cutoffs = collect_games(seed)
    summary.append(f"## Seed {seed}")
    summary.append(f"Games: {N_GAMES}, safety cut-offs excluded: {cutoffs}")
    summary.append("")

    ret_sum, ret_n = {}, {}
    V_td = {}
    used = []
    results = {}
    for g, (transitions, cut) in enumerate(games, 1):
        if not cut:
            used.extend(transitions)
            mc_process_game(transitions, ret_sum, ret_n)
            for s, a, s2, r in transitions:
                td_update(V_td, s, r, s2)
        if g not in CHECKPOINTS:
            continue

        # Model-based пересчитываем по всем играм до этой точки
        states = sorted({t[0] for t in used})
        counts, T, R = learn_model(used)
        history, converged, missing, affected = model_evaluation(
            states, fixed_policy, counts, T, R, MAX_SWEEPS, TOL)
        V_model = history[-1]
        V_mc = mc_values(ret_sum, ret_n)
        sweeps = len(history) - 1
        status = "converged" if converged else "NOT converged"
        # пары (s, a), которые ни разу не пробовали: при фиксированной политике
        # это всегда второе действие, модель для них не строится
        unobserved = sum(1 for s in states for a in (0, 1) if (s, a) not in counts)
        summary.append(f"- after {g} games: {len(states)} states visited, model "
                       f"{status} in {sweeps} sweeps, policy pair missing "
                       f"{len(missing)}, affected by missing successor "
                       f"{len(affected)}, unobserved (state, action) pairs "
                       f"{unobserved} of {2 * len(states)}")

        path = os.path.join(OUT_DIR, f"values-seed{seed}-n{g}.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["player_sum", "dealer_showing", "usable_ace", "visits",
                        "model_V", "mc_V", "td_V"])
            for s in states:
                mv = V_model.get(s)
                w.writerow([s[0], s[1], s[2], ret_n.get(s, 0),
                            "missing" if mv is None else f"{mv:.6f}",
                            f"{V_mc[s]:.6f}", f"{V_td[s]:.6f}"])
        results[g] = (dict(V_model), dict(V_mc), dict(V_td), dict(ret_n))
    summary.append("")

    # Таблицы по ace для последней точки
    V_model, V_mc, V_td, visits = results[N_GAMES]
    md = [f"# Fixed policy, seed {seed}, after {N_GAMES} games", "",
          "`—` = state never visited (no estimate). Values rounded to 2 decimals; "
          "full precision in the CSV files.", ""]
    for ace, name in ((0, "No usable ace"), (1, "Usable ace")):
        md.append(f"## {name}")
        md.append("")
        for title, vals, kind in (("Visit counts", visits, "count"),
                                  ("Model-based V", V_model, "value"),
                                  ("Monte Carlo V", V_mc, "value"),
                                  ("TD(0) V", V_td, "value")):
            md.append(f"### {title}")
            md.append("")
            md.append(grid(vals, ace, kind))
            md.append("")
    with open(os.path.join(OUT_DIR, f"tables-seed{seed}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return results


def compare_states(all_results, summary):
    # частые и редкие состояния выбираем по посещениям seed 11 после 10 000 игр
    visits = all_results[11][N_GAMES][3]
    ranked = sorted(visits, key=lambda s: visits[s])
    rare = [s for s in ranked if visits[s] >= 1][:3]
    frequent = ranked[-3:][::-1]
    summary.append("## Frequent vs rare states (selected by seed 11 visits)")
    summary.append("")
    summary.append("| State (sum, dealer, ace) | Seed | Games | Visits | Model | MC | TD |")
    summary.append("|---|---|---|---|---|---|---|")
    for s in frequent + rare:
        for seed in SEEDS:
            for g in CHECKPOINTS:
                V_model, V_mc, V_td, n = all_results[seed][g]
                if s not in n:
                    summary.append(f"| {s} | {seed} | {g} | 0 | — | — | — |")
                    continue
                summary.append(f"| {s} | {seed} | {g} | {n[s]} | {fmt(V_model.get(s))} "
                               f"| {fmt(V_mc.get(s))} | {fmt(V_td.get(s))} |")
    summary.append("")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    summary = ["# Fixed-policy evaluation summary", "",
               "Policy: hit below 20, stick at 20 or 21. Gamma 1.0, TD alpha 0.1, "
               f"model tolerance {TOL}, max {MAX_SWEEPS} sweeps.", ""]
    all_results = {}
    for seed in SEEDS:
        all_results[seed] = run_seed(seed, summary)
        print(f"seed {seed} done")
    compare_states(all_results, summary)
    with open(os.path.join(OUT_DIR, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(summary) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
