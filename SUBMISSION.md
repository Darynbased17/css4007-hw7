# HW7 submission — Blackjack

## AI-use declaration

I used Claude as a tutor and coding assistant

- **Part A and Part B (paper):** Claude explained each counting question and each
  learning rule step by step, with the worked numbers. I wrote everything by hand
  in my notebook and photographed it (`papers/`)
- **Part C and Part D (code):** Claude wrote the learning code (`learners.py`,
  `replay.py`, `blackjack_env.py`, `fixed_policy.py`, `qlearn.py`) and I ran it.
  I ran every command myself, compared the replay output with my notebook line by
  line and went through each function so that I can explain it.
- **Paper slips:** the replay found two copying mistakes in my Q-learning page.
  I kept the original page and list the slips in Part C below instead of
  rewriting the photos.

## Setup and reproduction

Gymnasium 1.4.0, NumPy 2.5.3, Matplotlib 3.11.2 (`requirements.txt`), Python 3.13+.
Environment: `Blackjack-v1`, `natural=False`, `sab=False`.

```bash
pip install -r requirements.txt
python replay.py         # Part C, writes outputs/paper-replay/
python fixed_policy.py   # Part D fixed policy, writes outputs/fixed-policy/
python qlearn.py         # Part D Q-learning + evaluation, writes outputs/q-learning/
```

All runs are seeded and give the same numbers on these versions.
`replay.py` and Part D use the same update functions from `learners.py`, so the
paper replay also checks the code used on simulated games.

## States, actions, rewards, termination

- **State (observation):** player sum, dealer's showing card (1 = ace) and whether
  the player holds a usable ace (an ace currently counted as 11).
- **Actions:** 0 = stick (end my turn), 1 = hit (draw a card).
- **Rewards:** +1 win, -1 loss, 0 draw, and 0 for every hit that does not end the game.
- **Termination:** the game ends when I stick (dealer draws to at least 17 and the
  result is decided) or when I go over 21.
- **Why the usable-ace flag:** the same sum carries different risk. A+6 = 17 can
  hit safely (a ten makes the ace count as 1, still 17), while 10+7 = 17 busts on
  a ten. Without the flag the learner would merge two situations that need
  different decisions (states C and D in Part B).

## Part A — Count states and actions

Handwritten answers: `papers/1.jpg` (Blackjack), `papers/3.jpg` and
`papers/6.jpg` (tic-tac-toe, Durak), `papers/5.jpg` (Nim and comparison table).

| Game | Representation | State-count formula | Type of count | Action representation | Legal actions in example | Hidden information |
|---|---|---|---|---|---|---|
| Blackjack | (sum 12–21, dealer 1–10, usable ace) | 10 × 10 × 2 = 200; Q-table 200 × 2 = 400 | exact for this restricted observation; only part of the full state (no sums 4–11, no END, no hidden card) | 2 labels: stick, hit | 2 | dealer's face-down card |
| Durak | own hand; opponent hand | C(36,6) = 1,947,792 hands; C(29,6) = 475,020 opponent hands | components only, not all game states | play one card / pick up / end attack | 6 (opening), 4 (defence vs 10♣: A♣, 7♥, Q♥, pick up) | opponent hand, order of the 23 stock cards |
| Tic-tac-toe | 9 cells × {empty, X, O} | 3^9 = 19,683 | upper bound (piece counts, game stops at first win; 5,478 reachable) | 9 labels (cells) | 5 (cells 4, 6, 7, 8, 9; X to move) | none |
| Nim (2,3,4) | (a, b, c) + player to move | 3 × 4 × 5 = 60 configurations; × 2 = 120 encodings | encoding count, not all reachable (e.g. (2,3,4) with player 2 to move) | (pile, number removed) | 9 at (2,3,4); 3 at (0,1,2); 0 at terminal | none |

Durak would need by far the largest Q-table: huge numbers of states plus hidden
information. The number of action labels is not the number legal now: the table
keeps a column for every label, but occupied cells, empty piles or cards that do
not beat the attack make some of them illegal in a given position.

## Part B — Paper calculations

| Method | Pages |
|---|---|
| Problem data and model-based learning | `papers/2.jpg`, `papers/4.jpg` |
| Direct evaluation (Monte Carlo) | `papers/9.jpg` |
| TD(0), two passes | `papers/7.jpg` |
| Q-learning, two passes, final table | `papers/8.jpg`, `papers/10.jpg` |

## Part C — Reproduce the calculations

One command: `python replay.py`.
Output: `outputs/paper-replay/replay-output.txt` (counts, probabilities, mean
rewards, both sweeps, every return, every TD and Q update, final tables) and
`outputs/paper-replay/paper-vs-program.md` (all 34 compared values).

32 of 34 values match exactly (differences below 1e-15, floating point only).
The two mismatches and a sample of the matches:

| Method | State / action | Sweep / pass / update | Paper result | Program result | Difference | Explanation |
| --- | --- | --- | --- | --- | --- | --- |
| Q-learning | (B, stick) | pass 1, update 8 | -0.08 | -0.01 | +0.07 | copying slip: I wrote the value from the row above. 0.1 + 0.1·(-1 - 0.1) = -0.01; my own update 10 already uses -0.01 as the old value, so later rows are unaffected |
| Q-learning | (B, stick) | pass 2, update 16 | -0.13922 | -0.0181 | +0.121 | same slip: 0.091 + 0.1·(-1 - 0.091) = -0.0181, which is what my final Q table on `papers/10.jpg` says |
| Model-based | A | V1, V2 | -1/3 | -0.333333 | 0 | match |
| Monte Carlo | A, B | final | -1/3, 0 | -0.333333, 0 | 0 | match |
| TD(0) | A, B | pass 2 | -0.14003, -0.0181 | -0.14003, -0.0181 | 0 | match |
| Q-learning | (A, hit) | pass 2 | -0.13922 | -0.13922 | 0 | match |

The original page is kept unchanged; the corrections are recorded here and in the CSV.

**Why the four final tables differ:** Monte Carlo and the learned model give the
full sample average for A (-1/3) at once. TD and Q-learning move only 10% toward
each target, so after two passes they are still at about -0.14. Q-learning uses
the maximum over both actions, so at update 9 it uses the untried (B, hit) = 0
instead of V(B) = -0.01 and gets -0.072 instead of TD's -0.073. Replaying fixed
histories checks the update formulas, not action selection or exploration.

## Part D — Simulated games

### Fixed-policy value estimates

Files in `outputs/fixed-policy/`:

- `games-seed{11,22,33}.csv` — every step: seed, game, step, observation, action,
  reward, next observation (`END` at game end), terminal flag;
- `values-seed{S}-n{100,1000,10000}.csv` — all visited states with visit count
  and the model-based, Monte Carlo and TD(0) estimates;
- `tables-seed{S}.md` — grids by player sum × dealer card, separately for usable
  ace and no usable ace, with visit counts; `—` = never visited;
- `summary.md` — convergence, missing information and the state comparison.

The three methods read the same saved games in the same order. No game hit the
100-action safety limit (0 cut-offs per seed).

**Missing information.** Visited decision states: 96–118 after 100 games, 243–247
after 1,000 and 280 after 10,000. Unvisited states have no estimate (shown as `—`),
not 0. Under the fixed policy only one action is ever taken in each state, so half
of the (state, action) pairs are unobserved (280 of 560 after 10,000 games); the
model has no transition or reward estimate for them, and none are filled from the
game rules. The policy pair of every visited state was observed and every observed
successor is itself a visited state, so no value was affected by missing successor
information. Model evaluation converged (tolerance 0.000001) in 5–12 sweeps at
every checkpoint; the observed transitions never form a cycle, so it ends quickly.

**Frequent vs rare states (seed 11):**

| State | Visits after 10k | Model | MC | TD |
|---|---|---|---|---|
| (20, 10, no ace) | 606 | +0.42 | +0.42 | +0.44 |
| (19, 10, no ace) | 447 | -0.73 | -0.74 | -0.72 |
| (18, 10, no ace) | 415 | -0.76 | -0.74 | -0.94 |
| (4, 6, no ace) | 1 | -0.69 | -1.00 | 0.00 |
| (4, 9, no ace) | 1 | -0.49 | +1.00 | 0.00 |

- **Frequent states:** model and Monte Carlo almost agree and change little from
  1,000 to 10,000 games (e.g. (20, 10) stays near +0.42 in all seeds).
- **TD with constant α = 0.1** keeps reacting to the last few visits, so even with
  hundreds of visits it is noisier (seed 22 gives +0.09 for (20, 10) while model
  and MC give +0.42).
- **Rare states:** Monte Carlo after one visit is just one game result (±1). The
  model reuses the well-estimated successor values, so it gives a smoother value
  (-0.69). TD moved only once, toward a successor value near 0 at that time.
- With more games every method changes less and the three come closer; there is
  no exact reference value to compare with.

### Q-learning and baseline evaluation

Training: 50,000 games per seed, α = 0.1, γ = 1, ε = 0.2 or 0, random tie-breaking
with `numpy.random.default_rng(training seed)`. Evaluation: frozen greedy table,
no exploration, no updates, 10,000 games, environment restarted with the
evaluation seed for each policy. No cut-offs in training or evaluation.

| Training seed | Policy / epsilon | Evaluation seed | Wins | Losses | Draws | Cut-offs | Mean reward |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | Q-learning ε 0.2 | 1011 | 4204 | 4894 | 902 | 0 | -0.0690 |
| 11 | Q-learning ε 0 | 1011 | 4102 | 4900 | 998 | 0 | -0.0798 |
| 11 | baseline hit < 20 | 1011 | 2962 | 6462 | 576 | 0 | -0.3500 |
| 22 | Q-learning ε 0.2 | 1022 | 4209 | 4847 | 944 | 0 | -0.0638 |
| 22 | Q-learning ε 0 | 1022 | 4161 | 4909 | 930 | 0 | -0.0748 |
| 22 | baseline hit < 20 | 1022 | 2935 | 6481 | 584 | 0 | -0.3546 |
| 33 | Q-learning ε 0.2 | 1033 | 4178 | 4941 | 881 | 0 | -0.0763 |
| 33 | Q-learning ε 0 | 1033 | 4227 | 4877 | 896 | 0 | -0.0650 |
| 33 | baseline hit < 20 | 1033 | 2950 | 6496 | 554 | 0 | -0.3546 |

### Plots and learned policies

- `outputs/q-learning/training-curves.png` — training mean reward per 1,000-game
  block (solid) and evaluation mean reward (dashed), one panel per seed.
- `outputs/q-learning/q-seed{S}-eps{E}.csv` — Q-values, visit counts and greedy
  action for every visited state.
- `outputs/q-learning/policies.md` — greedy hit/stick tables and stick/hit visit
  counts, separately for usable ace and no usable ace.
- `outputs/q-learning/evaluation.md` — the table above.

### Explain your results

- **Model, values or action values.** Model-based learning learns transitions and
  mean rewards, then computes V. Monte Carlo and TD(0) learn state values V
  directly. Q-learning learns action values Q(s, a).
- **Prediction vs control.** The first three only evaluate the given policy
  (hit below 20). Q-learning chooses actions: its greedy policy changes as Q changes.
- **Terminal updates.** On a transition to END the continuation is 0, so the
  target is just the final reward (+1, -1 or 0). Every value is built back from
  these terminal targets.
- **Usable aces.** With a usable ace the learned policy hits much more (mostly H
  for soft 13–18), because a hit cannot bust at once: the ace drops to 1. Without
  a usable ace it sticks on 13–16 against a weak dealer card (2–6) and hits
  against 7–10. Soft hands are rarer, so their tables are noisier.
- **Exploration and coverage.** With ε = 0.2 the training curve is lower (about
  -0.15) because 20% of moves are random, but after freezing the evaluation is
  similar to ε = 0. With ε = 0 the only randomness is tie-breaking; 16–21 visited
  states still have one action never tried, and their greedy choice rests on an
  initial 0, not on experience. Rarely visited states (low sums, soft hands)
  have noisy greedy actions, e.g. "stick on 5 against 9" for seed 11, ε 0.2.
- **Seeds.** ε = 0.2 was better for seeds 11 and 22, ε = 0 for seed 33; the gap
  (about 0.01) is small compared with the variation between seeds, so this run
  does not show which ε is better.
- **Did Q-learning improve on the baseline?** Yes, for all three seeds and both
  ε values: about -0.06 to -0.08 against -0.35 for hit-below-20. The baseline
  hits on 12–19 even against a weak dealer card and busts often (about 65%
  losses). Finite training does not guarantee an optimal policy; the noisy cells
  in `policies.md` show that it is not optimal yet.
