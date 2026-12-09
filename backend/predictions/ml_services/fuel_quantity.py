"""Integrate measured or predicted fuel-rate samples without assuming cadence."""

from datetime import datetime
import math

from .exceptions import FeatureValidationError


def integrate_fuel_rate(samples, max_gap_seconds):
    """Return kg using trapezoidal integration of ordered (timestamp, kg/s) samples."""
    if isinstance(max_gap_seconds, bool) or not isinstance(max_gap_seconds, (int, float)):
        raise FeatureValidationError("max_gap_seconds must be a positive finite number.")
    if not math.isfinite(max_gap_seconds) or max_gap_seconds <= 0:
        raise FeatureValidationError("max_gap_seconds must be a positive finite number.")
    if not isinstance(samples, (list, tuple)) or len(samples) < 2:
        raise FeatureValidationError("At least two fuel-rate samples are required.")

    parsed = []
    for timestamp, rate in samples:
        if isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError as exc:
                raise FeatureValidationError("Sample timestamps must be valid ISO datetimes.") from exc
        if not isinstance(timestamp, datetime) or timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise FeatureValidationError("Sample timestamps must be timezone-aware datetimes.")
        if isinstance(rate, bool):
            raise FeatureValidationError("Fuel rates must be finite nonnegative kg/s values.")
        try:
            rate = float(rate)
        except (TypeError, ValueError) as exc:
            raise FeatureValidationError("Fuel rates must be finite nonnegative kg/s values.") from exc
        if not math.isfinite(rate) or rate < 0:
            raise FeatureValidationError("Fuel rates must be finite nonnegative kg/s values.")
        parsed.append((timestamp.timestamp(), rate))

    quantity = 0.0
    for (previous_time, previous_rate), (current_time, current_rate) in zip(parsed, parsed[1:]):
        elapsed = current_time - previous_time
        if elapsed <= 0:
            raise FeatureValidationError("Sample timestamps must be strictly increasing without duplicates.")
        if elapsed > max_gap_seconds:
            raise FeatureValidationError("Sample gap exceeds max_gap_seconds; fuel quantity is incomplete.")
        quantity += (previous_rate + current_rate) * 0.5 * elapsed
    return quantity
