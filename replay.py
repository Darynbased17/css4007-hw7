# Часть C: повторяем бумажные расчёты на точных историях из data/
# Запуск: python replay.py

import csv
import os

from learners import (END, learn_model, model_evaluation, mc_process_game,
                      mc_values, td_update, q_update, STICK, HIT)

OUT_DIR = os.path.join("outputs", "paper-replay")
ACTION_NAME = {STICK: "stick", HIT: "hit"}

# Значения из тетради (paper/), чтобы сравнить с программой
PAPER = {
    ("model", "V1", "A"): -1 / 3, ("model", "V1", "B"): 0, ("model", "V1", "C"): 0,
    ("model", "V1", "D"): 0, ("model", "V1", "E"): 0,
    ("model", "V2", "A"): -1 / 3, ("model", "V2", "B"): 0, ("model", "V2", "C"): 0,
    ("model", "V2", "D"): 0, ("model", "V2", "E"): 0,
    ("mc", "final", "A"): -1 / 3, ("mc", "final", "B"): 0, ("mc", "final", "C"): 0,
    ("mc", "final", "D"): 0, ("mc", "final", "E"): 0,
    ("td", "pass 1", "A"): -0.08, ("td", "pass 1", "B"): -0.01,
    ("td", "pass 2", "A"): -0.14003, ("td", "pass 2", "B"): -0.0181,
    ("td", "pass 2", "C"): 0, ("td", "pass 2", "D"): 0, ("td", "pass 2", "E"): 0,
    ("q", "pass 1", "A,hit"): -0.08, ("q", "pass 1", "B,stick"): -0.08,
    ("q", "pass 2", "A,hit"): -0.13922, ("q", "pass 2", "A,stick"): 0,
    ("q", "pass 2", "B,stick"): -0.13922, ("q", "pass 2", "B,hit"): 0,
    ("q", "pass 2", "C,hit"): 0, ("q", "pass 2", "C,stick"): 0,
    ("q", "pass 2", "D,hit"): 0, ("q", "pass 2", "D,stick"): 0,
    ("q", "pass 2", "E,hit"): 0, ("q", "pass 2", "E,stick"): 0,
}


# Объяснения расхождений (бумага, страница papers/8.jpg)
EXPLAIN = {
    ("q", "pass 1", "B,stick"): "paper slip at update 8: copied -0.08 from the row "
    "above; correct 0.1 + 0.1*(-1 - 0.1) = -0.01, which the paper itself uses as "
    "old value at update 10",
    ("q", "pass 2", "B,stick"): "paper slip at update 16: copied -0.13922 from the "
    "row above; correct 0.091 + 0.1*(-1 - 0.091) = -0.0181, as in the paper's "
    "final Q table (papers/10.jpg)",
}


def load_games(path):
    games = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            g = int(row["game"])
            s2 = row["next_state"]
            games.setdefault(g, []).append(
                (row["state"], int(row["action"]), s2, float(row["reward"])))
    return [games[g] for g in sorted(games)]


def load_policy(path):
    # политика hit ниже 20 по суммам из states.csv
    policy = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            policy[row["label"]] = HIT if int(row["player_sum"]) < 20 else STICK
    return policy


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    games = load_games(os.path.join("data", "paper-games.csv"))
    policy_table = load_policy(os.path.join("data", "states.csv"))
    states = sorted(policy_table)
    lines = []
    program = {}

    def say(text=""):
        print(text)
        lines.append(text)

    # ---- 1. Model-based ----
    say("=== 1. Model-based ===")
    transitions = [t for g in games for t in g]
    counts, T, R = learn_model(transitions)
    for (s, a), nexts in sorted(counts.items()):
        total = sum(nexts.values())
        for s2, n in nexts.items():
            say(f"({s}, {ACTION_NAME[a]}) -> {s2}: count {n}/{total}, "
                f"T = {T[(s, a, s2)]:.6f}, mean R = {R[(s, a, s2)]:.6f}")
    for s in states:
        for a in (STICK, HIT):
            if (s, a) not in counts:
                say(f"({s}, {ACTION_NAME[a]}): unobserved")
    history, _, missing, affected = model_evaluation(
        states, lambda s: policy_table[s], counts, T, R, max_sweeps=2)
    for k, V in enumerate(history):
        say(f"V{k}: " + ", ".join(f"{s}={V[s]:.6f}" for s in states))
        if k > 0:
            for s in states:
                program[("model", f"V{k}", s)] = V[s]

    # ---- 2. Monte Carlo ----
    say()
    say("=== 2. Monte Carlo (every-visit, one pass) ===")
    ret_sum, ret_n = {}, {}
    for i, g in enumerate(games, 1):
        for s, G in mc_process_game(g, ret_sum, ret_n):
            say(f"game {i}: visit {s}, return {G:+.0f}")
    V = mc_values(ret_sum, ret_n)
    for s in states:
        say(f"{s}: N = {ret_n[s]}, sum = {ret_sum[s]:+.0f}, V = {V[s]:.6f}")
        program[("mc", "final", s)] = V[s]

    # ---- 3. TD(0) ----
    say()
    say("=== 3. TD(0), alpha 0.1, two passes ===")
    V = {}
    n = 0
    for p in (1, 2):
        for i, g in enumerate(games, 1):
            for s, a, s2, r in g:
                n += 1
                old, nv, target, new = td_update(V, s, r, s2)
                say(f"pass {p} update {n:2d} game {i}: {s}->{s2} old {old:.6f} "
                    f"r {r:+.0f} V(next) {nv:.6f} target {target:.6f} new {new:.6f}")
        say(f"after pass {p}: " + ", ".join(f"{s}={V.get(s, 0.0):.6f}" for s in states))
        for s in states:
            program[("td", f"pass {p}", s)] = V.get(s, 0.0)

    # ---- 4. Q-learning ----
    say()
    say("=== 4. Q-learning, alpha 0.1, two passes, fresh table ===")
    Q = {}
    n = 0
    for p in (1, 2):
        for i, g in enumerate(games, 1):
            for s, a, s2, r in g:
                n += 1
                old, mx, target, new = q_update(Q, s, a, r, s2)
                say(f"pass {p} update {n:2d} game {i}: ({s},{ACTION_NAME[a]})->{s2} "
                    f"old {old:.6f} r {r:+.0f} maxQ(next) {mx:.6f} "
                    f"target {target:.6f} new {new:.6f}")
        for s in states:
            for a in (HIT, STICK):
                program[("q", f"pass {p}", f"{s},{ACTION_NAME[a]}")] = Q.get((s, a), 0.0)
    say("final Q:")
    for s in states:
        qh, qs = Q.get((s, HIT), 0.0), Q.get((s, STICK), 0.0)
        if qh > qs:
            greedy = "hit"
        elif qs > qh:
            greedy = "stick"
        else:
            greedy = "tie"
        say(f"{s}: hit {qh:.6f}, stick {qs:.6f}, greedy {greedy}")

    with open(os.path.join(OUT_DIR, "replay-output.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # ---- Сравнение бумаги и программы ----
    rows = []
    for key, paper_value in PAPER.items():
        method, step, item = key
        prog = program[key]
        note = EXPLAIN.get(key, "match" if abs(prog - paper_value) < 1e-9 else "")
        rows.append((method, item, step, paper_value, prog, prog - paper_value, note))
    with open(os.path.join(OUT_DIR, "paper-vs-program.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "state_or_pair", "sweep_or_pass", "paper",
                    "program", "difference", "explanation"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], f"{r[3]:.10f}", f"{r[4]:.10f}",
                        f"{r[5]:.3e}", r[6]])
    md = ["| Method | State / action | Sweep / pass | Paper | Program | Difference "
          "| Explanation |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:.6f} | {r[4]:.6f} "
                  f"| {r[5]:+.2e} | {r[6]} |")
    with open(os.path.join(OUT_DIR, "paper-vs-program.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print()
    bad = [r for r in rows if abs(r[5]) > 1e-9]
    print(f"Compared {len(rows)} values, mismatches {len(bad)}")
    for r in bad:
        print(f"  {r[0]} {r[1]} {r[2]}: paper {r[3]}, program {r[4]:.6f}")


if __name__ == "__main__":
    main()
