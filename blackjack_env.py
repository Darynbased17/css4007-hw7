# Общий код для Части D: создать среду и сыграть одну игру

import gymnasium as gym

from learners import END

MAX_ACTIONS = 100  # защита от бесконечной игры


def make_env():
    return gym.make("Blackjack-v1", natural=False, sab=False)


# Наблюдение Gymnasium -> обычный кортеж (сумма, карта дилера, usable ace)
def to_obs(obs):
    return (int(obs[0]), int(obs[1]), int(obs[2]))


# Играет одну игру. choose(obs) возвращает действие
# seed передаём только в первую игру прогона, дальше среда продолжает свою случайность
# on_step(s, a, s2, r) вызывается после каждого хода (для Q-learning)
# Возвращает список переходов, итоговую награду и флаг cut-off
def play_game(env, choose, seed=None, on_step=None):
    if seed is None:
        obs, _ = env.reset()
    else:
        obs, _ = env.reset(seed=seed)
    s = to_obs(obs)
    transitions = []
    total = 0.0
    for _ in range(MAX_ACTIONS):
        a = choose(s)
        obs, r, terminated, truncated, _ = env.step(a)
        r = float(r)
        total += r
        # конец игры превращаем в END, даже если Gymnasium вернул наблюдение
        if terminated or truncated:
            s2 = END
        else:
            s2 = to_obs(obs)
        transitions.append((s, a, s2, r))
        if on_step is not None:
            on_step(s, a, s2, r)
        if s2 == END:
            return transitions, total, False
        s = s2
    return transitions, total, True
