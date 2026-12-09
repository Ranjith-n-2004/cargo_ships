"""Causal operational shaft-power quality gate used by the Phase 7 notebook."""

import math


def classify_operational_power_quality(current_power, previous_power=None, threshold=0.50):
    if current_power is None:
        return "MISSING_SHAFT_POWER"
    try:
        current = float(current_power)
    except (TypeError, ValueError):
        return "MISSING_SHAFT_POWER"
    if not math.isfinite(current):
        return "MISSING_SHAFT_POWER"
    if current < 0:
        return "NEGATIVE_SHAFT_POWER"
    if current == 0:
        return "ZERO_SHAFT_POWER"
    if previous_power is None:
        return "INSUFFICIENT_POWER_HISTORY"
    try:
        previous = float(previous_power)
    except (TypeError, ValueError):
        return "INSUFFICIENT_POWER_HISTORY"
    if not math.isfinite(previous):
        return "INSUFFICIENT_POWER_HISTORY"
    if previous < 0:
        return "INVALID_PREVIOUS_POWER"
    if previous == 0:
        return "POWER_RECOVERY_AFTER_ZERO"
    if abs(current - previous) / abs(previous) >= threshold:
        return "ABRUPT_SHAFT_POWER_CHANGE"
    return "NORMAL"
