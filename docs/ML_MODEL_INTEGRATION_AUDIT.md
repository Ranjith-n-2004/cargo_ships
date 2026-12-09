# ML Model Integration Audit

Audit performed against repository artifacts before implementation.

## Artifact inventory

| Component | Artifact | Size | Finding |
|---|---|---:|---|
| Production-candidate XGBoost | `data/Phase_7_XGBoost_Model_Development/XGBoost_QPSO_FullData_Model.json` | 328,887 bytes | Loads as `XGBRegressor`; 28 feature names match deployment metadata exactly. |
| XGBoost baseline | `data/Phase_7_XGBoost_Model_Development/XGBoost_Baseline_Model.json` | 5,133,947 bytes | Serialized XGBoost model; not selected as the QPSO artifact. |
| XGBoost baseline joblib | `data/Phase_7_XGBoost_Model_Development/XGBoost_Baseline_Model.joblib` | 3,261,722 bytes | Loads as `XGBRegressor`, not an MLP. |
| Deployment-schema MLP feature pipeline | `data/Phase_6_ML_Dataset_Preparation/Cell_37_Model_Preprocessing/MLP_Feature_Preprocessing_Pipeline.joblib` | 2,833 bytes | Scikit-learn `Pipeline`, 28 inputs; preprocessing only. |
| Deployment-schema MLP target scaler | `data/Phase_6_ML_Dataset_Preparation/Cell_37_Model_Preprocessing/MLP_Target_Scaler.joblib` | 591 bytes | `StandardScaler`, one target dimension; preprocessing only. |
| Trained MLP for 28-feature deployment schema | No matching artifact found | — | The preprocessing artifacts above do not constitute a trained MLP model. |
| Experimental vessel-specific MLP models | `notebooks/models/fuel_prediction/mlp/mlp_{triton,poseidon,ceto}_baseline.joblib` | 110,428–112,380 bytes each | Actual `MLPRegressor` baselines, each with separate scalers, target scaler and feature schema (16 or 17 inputs). Not compatible with the 28-feature deployment schema or validated for cargo-vessel operation. |
| XGBoost deployment metadata | `data/Phase_7_XGBoost_Model_Development/Operational_XGBoost_QPSO_Deployment_Metadata.json` | 2,067 bytes | Declares target, units, exact schema and operational quality gate. |
| QPSO tuning configuration | `data/Phase_7_XGBoost_Model_Development/QPSO_Optimized_Parameters.json` | 1,116 bytes | Available; the full-data QPSO XGBoost model is the tuned artifact. |
| QPSO feature selection | `data/Phase_6_ML_Dataset_Preparation/Cell_35_Final_Feature_Selection/Corrected_Feature_Selection_Summary.json` | 475 bytes | Feature audit exists; deployment model retains all 28 features. Separate vessel-specific QPSO reports use incompatible 17-feature schemas. |

The authoritative feature order is in `Operational_XGBoost_QPSO_Deployment_Metadata.json`. The target is `Consumer_Total_MomentaryFuel` in kg/s. XGBoost uses no imputation or scaling and preserves native missing values, but deployment quality gates reject missing, zero or negative shaft power, abrupt changes and insufficient history. The deployment-schema MLP pipeline specifies median imputation, standard scaling, target scaling and training-only fitting. No matching trained model exists.

## Compatibility verification

- The QPSO XGBoost JSON loaded with the workspace environment (XGBoost 3.2.0) as an `XGBRegressor` with 28 features. Names and order match deployment metadata.
- A one-row schema inference smoke check completed. It verifies artifact execution, not accuracy or cargo-vessel suitability.
- The deployment-schema MLP preprocessing pipeline and target scaler load and match their declared dimensions. The three notebook MLP baselines also load and infer with their own preprocessors and inverse target scalers; their 16/17-feature schemas differ from the deployment model.
- The model target is a rate (kg/s), not segment or voyage fuel quantity. Converting it to kg requires a valid time series or justified duration and a passed operational readiness gate.
- The model development report states its training data contains cruise and offshore support vessels rather than cargo vessels.
- No reusable QPSO training or tuning implementation was found in the Django backend. Tuning is a development-time artifact; it is not part of inference.

## Backend and frontend readiness

- Authenticated `POST /api/predictions/fuel/` exists, but returns HTTP 503 until operational readiness is demonstrated. Prediction history storage already exists.
- The frontend request has seven voyage-level values. The deployment model requires 28 inputs, including measured total shaft power, bearing, seabed depth and contemporaneous weather/ocean measurements.
- Backend vessel, voyage, AIS and weather records do not provide a validated, complete, time-aligned 28-feature mapping or adequate shaft-power history. The weather model stores only wind speed and wave height.
- The artifact metadata explicitly marks predictions with missing or invalid power history as ineligible for voyage optimization. A complete feature dictionary alone does not establish cargo-vessel applicability or pass the quality gate.
- Accounting has storage models but no configured fuel price or emission-factor reference data. A production accounting write cannot be derived safely from a fuel-rate output alone.

## Readiness decision

**ML_INTEGRATION_PARTIALLY_COMPLETED** is the maximum supportable status. The QPSO XGBoost artifact and exact schema are verified and exposed through a lazy diagnostic inference service. Experimental MLP baselines and the 28-feature MLP transforms are verified but cannot be combined because their schemas differ and cargo-vessel applicability is unvalidated. Operational prediction remains unavailable until a deployment-compatible trained MLP is available, cargo-vessel applicability is validated, time-aligned operational feature sources are connected, and the shaft-power quality gate is satisfied. The artifact smoke check is not evidence of production prediction readiness.
