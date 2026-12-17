#!/usr/bin/env python3
"""optimization.py — Lightweight simulated annealing optimizer."""

import math
import random
from typing import Callable, Tuple


def simulated_annealing_1d(cost_fn: Callable[[float], float], start: float = 0.0, steps: int = 200, seed: int = 42) -> Tuple[float, float]:
    rng = random.Random(seed)
    x = start
    best_x, best_cost = x, cost_fn(x)
    temp = 1.0
    for _ in range(steps):
        cand = x + rng.uniform(-0.5, 0.5)
        c_x, c_cand = cost_fn(x), cost_fn(cand)
        if c_cand < c_x or rng.random() < math.exp(-(c_cand - c_x) / max(temp, 1e-6)):
            x = cand
            if c_cand < best_cost:
                best_x, best_cost = cand, c_cand
        temp *= 0.98
    return best_x, best_cost
