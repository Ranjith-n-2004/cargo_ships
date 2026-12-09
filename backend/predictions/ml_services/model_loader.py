import json
import logging
from functools import lru_cache

import joblib
import xgboost as xgb

from .exceptions import ModelUnavailableError
from .model_registry import MODEL_REGISTRY, ModelSpec

logger = logging.getLogger(__name__)


def get_model_metadata(model_name="XGBoost"):
    spec = _get_spec(model_name)
    if not spec.metadata or not spec.metadata.is_file():
        raise ModelUnavailableError(f"Metadata for {model_name} is unavailable.")
    try:
        with spec.metadata.open(encoding="utf-8") as metadata_file:
            return json.load(metadata_file)
    except (OSError, json.JSONDecodeError) as exc:
        logger.exception("Unable to read metadata for %s", model_name)
        raise ModelUnavailableError(f"Metadata for {model_name} could not be read.") from exc


def _get_spec(model_name: str) -> ModelSpec:
    try:
        return MODEL_REGISTRY[model_name]
    except KeyError as exc:
        raise ModelUnavailableError(f"Unsupported prediction model: {model_name}.") from exc


@lru_cache(maxsize=4)
def load_model(model_name="XGBoost"):
    """Load a trusted, project-owned model once per application worker."""
    spec = _get_spec(model_name)
    if model_name == "MLP":
        raise ModelUnavailableError(
            "No trained MLP artifact is registered for the 28-feature deployment schema."
        )
    if spec.artifact is None or not spec.artifact.is_file():
        raise ModelUnavailableError(f"The trained {model_name} model artifact is unavailable.")

    try:
        metadata = get_model_metadata(model_name)
        model = xgb.XGBRegressor()
        model.load_model(str(spec.artifact))
        booster_features = model.get_booster().feature_names
        expected_features = metadata.get("features", [])
        if not booster_features or list(booster_features) != expected_features:
            raise ModelUnavailableError(
                "The XGBoost feature order does not match its deployment metadata."
            )
        if model.n_features_in_ != len(expected_features):
            raise ModelUnavailableError(
                "The XGBoost feature count does not match its deployment metadata."
            )
        return model
    except ModelUnavailableError:
        raise
    except Exception as exc:  # Library/version and corrupt-artifact failures are surfaced explicitly.
        logger.exception("Unable to load model artifact %s", spec.artifact)
        raise ModelUnavailableError(
            f"The {model_name} model artifact could not be loaded by the installed XGBoost version."
        ) from exc


@lru_cache(maxsize=2)
def load_mlp_preprocessing():
    """Load the verified MLP transforms independently of its missing trained model."""
    spec = _get_spec("MLP")
    if not spec.feature_preprocessor or not spec.feature_preprocessor.is_file():
        raise ModelUnavailableError("The MLP feature preprocessing artifact is unavailable.")
    if not spec.target_transformer or not spec.target_transformer.is_file():
        raise ModelUnavailableError("The MLP target scaler artifact is unavailable.")

    try:
        feature_pipeline = joblib.load(spec.feature_preprocessor)
        target_scaler = joblib.load(spec.target_transformer)
        metadata = get_model_metadata("XGBoost")
        expected_features = metadata.get("features", [])
        pipeline_features = getattr(feature_pipeline, "feature_names_in_", None)
        if pipeline_features is None or list(pipeline_features) != expected_features:
            raise ModelUnavailableError(
                "The MLP preprocessing feature order does not match the deployment schema."
            )
        if getattr(target_scaler, "n_features_in_", None) != 1:
            raise ModelUnavailableError("The MLP target scaler must contain one target dimension.")
        return feature_pipeline, target_scaler
    except ModelUnavailableError:
        raise
    except Exception as exc:
        logger.exception("Unable to load the MLP preprocessing artifacts")
        raise ModelUnavailableError("The MLP preprocessing artifacts could not be loaded.") from exc
