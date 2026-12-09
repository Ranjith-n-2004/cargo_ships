import math

from .exceptions import FeatureValidationError
from .feature_builder import build_feature_frame
from .model_loader import get_model_metadata, load_model


def predict_fuel_rate(features, model_name="XGBoost"):
    """Return the model's instantaneous rate in kg/s, without implying voyage fuel."""
    if model_name != "XGBoost":
        raise FeatureValidationError(f"{model_name} prediction is unavailable.")

    feature_frame = build_feature_frame(features, model_name)
    model = load_model(model_name)
    prediction = float(model.predict(feature_frame).reshape(-1)[0])
    if not math.isfinite(prediction) or prediction < 0:
        raise FeatureValidationError("The model returned an invalid fuel-rate prediction.")

    metadata = get_model_metadata(model_name)
    return {
        "predictedRateKgPerSecond": prediction,
        "target": metadata.get("target"),
        "targetUnit": metadata.get("target_unit"),
        "modelName": "XGBoost",
        "modelVersion": "QPSO-FullData",
        "featureCount": len(feature_frame.columns),
    }
