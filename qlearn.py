# Часть D, вторая половина: Q-learning, оценка замороженной таблицы и baseline
# Запуск: python qlearn.py

import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from blackjack_env import make_env, play_game
from learners import (fixed_policy, q_update, greedy_action, STICK, HIT)

SEEDS = [11, 22, 33]
EVAL_SEED = {11: 1011, 22: 1022, 33: 1033}
EPSILONS = [0.2, 0.0]
TRAIN_GAMES = 50_000
EVAL_GAMES = 10_000
BLOCK = 1_000
OUT_DIR = os.path.join("outputs", "q-learning")


def train(seed, epsilon):
    env = make_env()
    rng = np.random.default_rng(seed)  # для исследования и ничьих
    Q = {}
    visits = {}
    rewards = []
    cutoffs = 0

    def choose(s):
        # при epsilon 0 ветка исследования убрана совсем
        if epsilon > 0 and rng.random() < epsilon:
            return int(rng.integers(2))
        return greedy_action(Q, s, rng)

    def learn(s, a, s2, r):
        q_update(Q, s, a, r, s2)
        visits[(s, a)] = visits.get((s, a), 0) + 1

    for g in range(TRAIN_GAMES):
        first_seed = seed if g == 0 else None
        _, total, cut = play_game(env, choose, seed=first_seed, on_step=learn)
        if cut:
            cutoffs += 1
        else:
            rewards.append(total)
    env.close()
    return Q, visits, rewards, cutoffs


# Оценка без обучения и без исследования
def evaluate(choose, eval_seed):
    env = make_env()
    wins = losses = draws = cutoffs = 0
    total = 0.0
    for g in range(EVAL_GAMES):
        first_seed = eval_seed if g == 0 else None
        _, reward, cut = play_game(env, choose, seed=first_seed)
        if cut:
            cutoffs += 1
            continue
        total += reward
        if reward > 0:
            wins += 1
        elif reward < 0:
            losses += 1
        else:
            draws += 1
    env.close()
    played = EVAL_GAMES - cutoffs
    return wins, losses, draws, cutoffs, total / played


def save_q_table(Q, visits, seed, epsilon):
    states = sorted({s for (s, a) in visits})
    path = os.path.join(OUT_DIR, f"q-seed{seed}-eps{epsilon}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["player_sum", "dealer_showing", "usable_ace", "Q_stick", "Q_hit",
                    "N_stick", "N_hit", "greedy"])
        for s in states:
            qs, qh = Q.get((s, STICK), 0.0), Q.get((s, HIT), 0.0)
            greedy = "hit" if qh > qs else "stick" if qs > qh else "tie"
            w.writerow([s[0], s[1], s[2], f"{qs:.6f}", f"{qh:.6f}",
                        visits.get((s, STICK), 0), visits.get((s, HIT), 0), greedy])


# Таблица действий: H = hit, S = stick, ? = ничья, . = состояние не посещали
def policy_grid(Q, visits, ace):
    lines = ["| sum \\ dealer | " + " | ".join(str(d) for d in range(1, 11)) + " |",
             "|" + "---|" * 11]
    for p in range(4, 22):
        cells = []
        for d in range(1, 11):
            s = (p, d, ace)
            if visits.get((s, STICK), 0) + visits.get((s, HIT), 0) == 0:
                cells.append(".")
                continue
            qs, qh = Q.get((s, STICK), 0.0), Q.get((s, HIT), 0.0)
            cells.append("H" if qh > qs else "S" if qs > qh else "?")
        lines.append(f"| {p} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def count_grid(visits, ace):
    lines = ["| sum \\ dealer | " + " | ".join(str(d) for d in range(1, 11)) + " |",
             "|" + "---|" * 11]
    for p in range(4, 22):
        cells = []
        for d in range(1, 11):
            s = (p, d, ace)
            cells.append(f"{visits.get((s, STICK), 0)}/{visits.get((s, HIT), 0)}")
        lines.append(f"| {p} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    results = []
    curves = {}
    policy_md = ["# Greedy policies after 50,000 training games", "",
                 "H = hit, S = stick, ? = tie (both Q equal), . = state never visited. "
                 "Counts table: stick visits / hit visits.", ""]

    for seed in SEEDS:
        eval_seed = EVAL_SEED[seed]
        for eps in EPSILONS:
            Q, visits, rewards, train_cut = train(seed, eps)
            save_q_table(Q, visits, seed, eps)
            curves[(seed, eps)] = [np.mean(rewards[i:i + BLOCK])
                                   for i in range(0, len(rewards), BLOCK)]

            # таблица заморожена: новые обновления не делаем
            rng = np.random.default_rng(eval_seed)
            res = evaluate(lambda s: greedy_action(Q, s, rng), eval_seed)
            results.append((seed, f"Q-learning eps {eps}", eval_seed, *res, train_cut))
            print(f"seed {seed} eps {eps}: W {res[0]} L {res[1]} D {res[2]} "
                  f"mean {res[4]:+.4f}, train cut-offs {train_cut}")

            policy_md.append(f"## Seed {seed}, epsilon {eps}")
            policy_md.append("")
            for ace, name in ((0, "No usable ace"), (1, "Usable ace")):
                policy_md.append(f"### {name}: greedy action")
                policy_md.append("")
                policy_md.append(policy_grid(Q, visits, ace))
                policy_md.append("")
                policy_md.append(f"### {name}: visits (stick/hit)")
                policy_md.append("")
                policy_md.append(count_grid(visits, ace))
                policy_md.append("")

        # baseline с тем же seed оценки, среда запускается заново
        res = evaluate(fixed_policy, eval_seed)
        results.append((seed, "baseline hit<20", eval_seed, *res, 0))
        print(f"seed {seed} baseline: W {res[0]} L {res[1]} D {res[2]} mean {res[4]:+.4f}")

    with open(os.path.join(OUT_DIR, "policies.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(policy_md))

    table = ["| Training seed | Policy / epsilon | Evaluation seed | Wins | Losses | "
             "Draws | Cut-offs | Mean reward |",
             "|---|---|---|---|---|---|---|---|"]
    for seed, name, es, w, l, d, c, mean, _ in results:
        table.append(f"| {seed} | {name} | {es} | {w} | {l} | {d} | {c} | {mean:+.4f} |")
    with open(os.path.join(OUT_DIR, "evaluation.md"), "w", encoding="utf-8") as f:
        f.write("# Frozen-policy evaluation, 10,000 games each\n\n" + "\n".join(table) + "\n")
    print("\n".join(table))

    # График: линии = обучение по блокам 1000 игр, пунктир = оценка
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
    for ax, seed in zip(axes, SEEDS):
        x = np.arange(1, TRAIN_GAMES // BLOCK + 1) * BLOCK
        for eps, color in ((0.2, "tab:blue"), (0.0, "tab:orange")):
            ax.plot(x, curves[(seed, eps)], color=color, label=f"training eps {eps}")
        for seed_r, name, es, w, l, d, c, mean, _ in results:
            if seed_r != seed:
                continue
            style = {"Q-learning eps 0.2": "tab:blue", "Q-learning eps 0.0": "tab:orange",
                     "baseline hit<20": "black"}[name]
            ax.axhline(mean, color=style, linestyle="--", label=f"eval {name}")
        ax.set_title(f"Training seed {seed}")
        ax.set_xlabel("training games")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel(f"mean reward per {BLOCK}-game block")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "training-curves.png"), dpi=120)


if __name__ == "__main__":
    main()
