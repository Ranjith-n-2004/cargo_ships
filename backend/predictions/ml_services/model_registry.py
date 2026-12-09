from dataclasses import dataclass
from pathlib import Path

from django.conf import settings


PROJECT_ROOT = Path(settings.BASE_DIR).parent
MODEL_ROOT = PROJECT_ROOT / "data" / "Phase_7_XGBoost_Model_Development"
PREPROCESSING_ROOT = (
    PROJECT_ROOT
    / "data"
    / "Phase_6_ML_Dataset_Preparation"
    / "Cell_37_Model_Preprocessing"
)


@dataclass(frozen=True)
class ModelSpec:
    name: str
    algorithm: str
    version: str
    artifact: Path | None
    metadata: Path | None
    feature_preprocessor: Path | None = None
    target_transformer: Path | None = None


MODEL_REGISTRY = {
    "XGBoost": ModelSpec(
        name="XGBoost QPSO FullData",
        algorithm="XGBoost",
        version="QPSO-FullData",
        artifact=MODEL_ROOT / "XGBoost_QPSO_FullData_Model.json",
        metadata=MODEL_ROOT / "Operational_XGBoost_QPSO_Deployment_Metadata.json",
    ),
    # No trained MLP artifact matches the 28-feature deployment schema.
    "MLP": ModelSpec(
        name="MLP",
        algorithm="MLPRegressor",
        version="unavailable",
        artifact=None,
        metadata=None,
        feature_preprocessor=PREPROCESSING_ROOT / "MLP_Feature_Preprocessing_Pipeline.joblib",
        target_transformer=PREPROCESSING_ROOT / "MLP_Target_Scaler.joblib",
    ),
}
