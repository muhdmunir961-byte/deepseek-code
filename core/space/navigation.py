#!/usr/bin/env python3
"""navigation.py — Circular-to-circular Hohmann transfer delta-v calculation."""

import math
from typing import Dict

MU_EARTH_KM3_S2 = 398_600.4418


def hohmann_delta_v(r1_km: float, r2_km: float, mu: float = MU_EARTH_KM3_S2) -> Dict[str, float]:
    v1 = math.sqrt(mu / r1_km)
    v2 = math.sqrt(mu / r2_km)
    a = 0.5 * (r1_km + r2_km)
    vp = math.sqrt(mu * (2.0 / r1_km - 1.0 / a))
    va = math.sqrt(mu * (2.0 / r2_km - 1.0 / a))
    dv1 = abs(vp - v1)
    dv2 = abs(v2 - va)
    return {"dv1_km_s": round(dv1, 4), "dv2_km_s": round(dv2, 4), "total_km_s": round(dv1 + dv2, 4)}
