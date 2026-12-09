"""Audited, explicit operational readiness contract for the deployed model."""

from .model_loader import get_model_metadata


PARTIAL_FEATURES = {
    "Ship_Bearing": ("AIS course/heading", "present in AIS records; bearing semantics and time alignment unverified"),
    "Ship_SpeedOverGround": ("AIS speed over ground", "present in AIS records; unit and time alignment unverified"),
    "Weather_WaveHeight": ("weather wave height", "field exists; source coverage and time alignment unverified"),
    "Weather_WindSpeed10M": ("weather wind speed", "field exists; source unit is ambiguous and time alignment unverified"),
}
CRITICAL_FEATURES = {
    "Consumer_Total_ShaftPower": "No validated shaft-power time-series source is connected.",
    "Environment_SeaFloorDepth": "No validated sea-floor-depth source is connected.",
    "Ship_Bearing": "AIS bearing meaning and unit are not verified against the trained feature.",
    "Ship_SpeedOverGround": "AIS speed unit and timestamp alignment are not verified.",
}


def get_fuel_prediction_readiness():
    metadata = get_model_metadata("XGBoost")
    features = []
    for name in metadata["features"]:
        partial = PARTIAL_FEATURES.get(name)
        features.append({
            "name": name,
            "status": "partial_unverified" if partial else "missing_source",
            "source": partial[0] if partial else None,
            "detail": CRITICAL_FEATURES.get(name) or (partial[1] if partial else "No connected and unit-verified source is registered."),
            "critical": name in CRITICAL_FEATURES,
        })
    return {
        "status": "blocked",
        "predictionAvailable": False,
        "summary": "Operational fuel prediction is blocked: required feature sources and cargo-vessel validation are incomplete.",
        "features": features,
        "models": {
            "XGBoost": {"artifact": "verified", "operationallyAvailable": False, "targetUnit": metadata["target_unit"]},
            "MLP": {"artifact": "unavailable", "operationallyAvailable": False, "detail": "No trained MLP artifact matches the 28-feature deployment schema."},
        },
        "blockers": [
            "Shaft power and sea-floor depth have no connected validated source.",
            "AIS and weather feature semantics, units, and timestamp alignment are not fully verified.",
            "The development model has not been validated on cargo vessels.",
        ],
    }
