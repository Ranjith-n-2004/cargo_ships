import math

import pandas as pd

from .exceptions import FeatureValidationError
from .model_loader import get_model_metadata


def build_feature_frame(features, model_name="XGBoost"):
    """Create one ordered row using the model's authoritative deployment schema."""
    if not isinstance(features, dict):
        raise FeatureValidationError("features must be an object keyed by trained feature name.")

    feature_names = get_model_metadata(model_name).get("features", [])
    if not feature_names:
        raise FeatureValidationError("The model feature schema is empty.")

    missing = [name for name in feature_names if name not in features or features[name] is None]
    if missing:
        raise FeatureValidationError("Missing required model features: " + ", ".join(missing))

    values = []
    invalid = []
    for name in feature_names:
        value = features[name]
        if isinstance(value, bool):
            invalid.append(name)
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            invalid.append(name)
            continue
        if not math.isfinite(number):
            invalid.append(name)
            continue
        values.append(number)

    if invalid:
        raise FeatureValidationError(
            "Model features must be finite numeric values: " + ", ".join(invalid)
        )

    return pd.DataFrame([values], columns=feature_names)
