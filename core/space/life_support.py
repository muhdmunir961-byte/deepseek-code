#!/usr/bin/env python3
"""life_support.py — ECLSS cabin telemetry threshold evaluator."""

from typing import Dict, List


def evaluate_eclss(o2_percent: float, co2_ppm: float, pressure_kpa: float) -> Dict[str, object]:
    alerts: List[str] = []
    if not (19.5 <= o2_percent <= 23.5):
        alerts.append(f"O2 out of nominal range: {o2_percent}%")
    if co2_ppm > 1000:
        alerts.append(f"CO2 elevated: {co2_ppm} ppm")
    if not (95.0 <= pressure_kpa <= 105.0):
        alerts.append(f"Cabin pressure out of nominal range: {pressure_kpa} kPa")
    return {"nominal": len(alerts) == 0, "alerts": alerts}
