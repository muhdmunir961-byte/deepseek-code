#!/usr/bin/env python3
"""algorithms.py — Bell state probability distribution (simulated)."""

from typing import Dict


def bell_state_probabilities() -> Dict[str, float]:
    """Return ideal measurement probabilities for |Φ+> = (|00> + |11>) / sqrt(2)."""
    return {"00": 0.5, "01": 0.0, "10": 0.0, "11": 0.5}
