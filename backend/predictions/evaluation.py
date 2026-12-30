"""Read-only evaluation on the saved chronological split using the Phase 7 model."""
import logging
import numpy as np
import pandas as pd
from django.conf import settings
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from xgboost.core import XGBoostError

from .ml_services.exceptions import ModelUnavailableError
from .ml_services.model_loader import get_model_metadata, load_model


def evaluate_test_split():
    metadata = get_model_metadata()
    features = metadata["features"]
    target = metadata["target"]
    path = (settings.BASE_DIR.parent / "data" / "Phase_6_ML_Dataset_Preparation"
            / "Cell_35_Chronological_Data_Splits" / "Test.parquet")
    rows = pd.read_parquet(path)
    # Preserve native missing values exactly as in the offline experiment.
    actual = rows[target].to_numpy(dtype=float)
    predicted = load_model("XGBoost").predict(rows[features]).astype(float)
    if not len(actual) or not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Invalid test data or model output")
    rows = rows.assign(predicted=predicted)

    def metrics(frame, name):
        measured = frame[target].to_numpy(dtype=float)
        error = frame["predicted"].to_numpy() - measured
        variation = np.sum((measured - measured.mean()) ** 2)
        return {
            "name": name, "count": len(frame),
            "mae": float(np.abs(error).mean()),
            "rmse": float(np.sqrt(np.mean(error ** 2))),
            "r2": float(1 - np.sum(error ** 2) / variation) if variation else None,
        }

    groups = rows.groupby("Dataset")
    return {
        "featureCount": len(features),
        "metrics": [metrics(rows, "All vessels")] + [metrics(group, name) for name, group in groups],
        "examples": [
            {"name": row["Dataset"], "actual": float(row[target]), "predicted": float(row["predicted"])}
            for _, row in groups.head(1).iterrows()
        ],
    }


class FuelEvaluationView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        try:
            return Response(evaluate_test_split())
        except (OSError, ImportError, ValueError, KeyError, ModelUnavailableError, XGBoostError):
            logging.getLogger(__name__).exception("Fuel evaluation failed")
            return Response({"detail": "Check the Phase 6 test data and Phase 7 model files."}, status=503)
