# Четыре метода обучения. Одни и те же функции используют replay.py (Часть C)
# и fixed_policy.py / qlearn.py (Часть D)

END = "END"
STICK = 0
HIT = 1
GAMMA = 1.0
ALPHA = 0.1


# Политика из задания: брать карту ниже 20, стоять на 20 и 21
def fixed_policy(obs):
    player_sum = obs[0]
    if player_sum < 20:
        return HIT
    return STICK


# ---------- 1. Model-based ----------

# transitions: список (s, a, s2, r)
# counts[(s, a)][s2] = сколько раз видели переход
# reward_sum[(s, a, s2)] = сумма наград на этом переходе
def learn_model(transitions):
    counts = {}
    reward_sum = {}
    for s, a, s2, r in transitions:
        if (s, a) not in counts:
            counts[(s, a)] = {}
        counts[(s, a)][s2] = counts[(s, a)].get(s2, 0) + 1
        reward_sum[(s, a, s2)] = reward_sum.get((s, a, s2), 0) + r

    T = {}
    R = {}
    for (s, a), nexts in counts.items():
        total = sum(nexts.values())
        for s2, n in nexts.items():
            T[(s, a, s2)] = n / total
            R[(s, a, s2)] = reward_sum[(s, a, s2)] / n
    return counts, T, R


# Состояния, для которых V посчитать нельзя
# missing: пару (s, политика(s)) ни разу не видели
# affected: пара видна, но один из следующих состояний без значения
def find_missing(states, policy, counts):
    missing = set()
    for s in states:
        if (s, policy(s)) not in counts:
            missing.add(s)

    affected = set()
    changed = True
    while changed:
        changed = False
        for s in states:
            if s in missing or s in affected:
                continue
            for s2 in counts[(s, policy(s))]:
                if s2 == END:
                    continue
                if s2 not in states or s2 in missing or s2 in affected:
                    affected.add(s)
                    changed = True
                    break
    return missing, affected


# Синхронная оценка политики по выученной модели
# max_sweeps: сколько проходов максимум, tol: порог сходимости (None = без порога)
# Возвращает историю V после каждого прохода, флаг сходимости и пропуски
def model_evaluation(states, policy, counts, T, R, max_sweeps, tol=None):
    missing, affected = find_missing(states, policy, counts)
    good = [s for s in states if s not in missing and s not in affected]

    V = {}
    for s in states:
        V[s] = 0.0 if s in good else None
    history = [dict(V)]
    converged = False

    for sweep in range(max_sweeps):
        new_V = dict(V)
        delta = 0.0
        for s in good:
            a = policy(s)
            total = 0.0
            for s2 in counts[(s, a)]:
                if s2 == END:
                    next_v = 0.0
                else:
                    next_v = V[s2]
                total += T[(s, a, s2)] * (R[(s, a, s2)] + GAMMA * next_v)
            new_V[s] = total
            delta = max(delta, abs(total - V[s]))
        # новые значения считаются только из старых, поэтому заменяем после прохода
        V = new_V
        history.append(dict(V))
        if tol is not None and delta < tol:
            converged = True
            break
    return history, converged, missing, affected


# ---------- 2. Monte Carlo (every-visit) ----------

# game: список (s, a, s2, r) одной игры
# Идём с конца: return = награда + return следующего шага (gamma = 1)
def mc_process_game(game, ret_sum, ret_n):
    G = 0.0
    out = []
    for s, a, s2, r in reversed(game):
        G = r + GAMMA * G
        ret_sum[s] = ret_sum.get(s, 0.0) + G
        ret_n[s] = ret_n.get(s, 0) + 1
        out.append((s, G))
    out.reverse()
    return out


def mc_values(ret_sum, ret_n):
    V = {}
    for s in ret_sum:
        V[s] = ret_sum[s] / ret_n[s]
    return V


# ---------- 3. TD(0) ----------

# V(s) <- V(s) + alpha * (r + V(s2) - V(s)), для END продолжение = 0
def td_update(V, s, r, s2, alpha=ALPHA):
    old = V.get(s, 0.0)
    if s2 == END:
        next_v = 0.0
    else:
        next_v = V.get(s2, 0.0)
    target = r + GAMMA * next_v
    V[s] = old + alpha * (target - old)
    return old, next_v, target, V[s]


# ---------- 4. Q-learning ----------

def best_q(Q, s):
    if s == END:
        return 0.0
    return max(Q.get((s, STICK), 0.0), Q.get((s, HIT), 0.0))


# Q(s,a) <- Q(s,a) + alpha * (r + max Q(s2, .) - Q(s,a))
# max берётся по обоим действиям, даже если одно ни разу не пробовали (= 0)
def q_update(Q, s, a, r, s2, alpha=ALPHA):
    old = Q.get((s, a), 0.0)
    max_next = best_q(Q, s2)
    target = r + GAMMA * max_next
    Q[(s, a)] = old + alpha * (target - old)
    return old, max_next, target, Q[(s, a)]


# Жадное действие, ничью решает генератор rng случайно
def greedy_action(Q, s, rng):
    q_stick = Q.get((s, STICK), 0.0)
    q_hit = Q.get((s, HIT), 0.0)
    if q_hit > q_stick:
        return HIT
    if q_stick > q_hit:
        return STICK
    return int(rng.integers(2))
