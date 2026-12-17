#!/usr/bin/env python3
"""simulation.py — Single-qubit Hadamard statevector transform."""

import math
from typing import Tuple


def apply_single_qubit_hadamard(alpha: complex = 1 + 0j, beta: complex = 0 + 0j) -> Tuple[complex, complex]:
    s = 1.0 / math.sqrt(2.0)
    return ((alpha + beta) * s, (alpha - beta) * s)
