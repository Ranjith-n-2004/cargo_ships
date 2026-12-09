# Project Audit and Implementation Report

## Audited frontend

- Base API contract: `frontend-main/src/services/fleetApi.ts`
- API transport: `frontend-main/src/services/apiClient.ts`
- TypeScript contracts: `frontend-main/src/types/fleet.ts`
- UI modules: 16 feature modules under `frontend-main/src/modules/`
- Frontend tests: 9 test files under `frontend-main/src/tests/`
- Collection methods require direct arrays without a `{data: ...}` wrapper.
- The frontend stores JWTs in localStorage when Remember is selected and sessionStorage otherwise.
- The frontend requires authentication for protected modules, supports explicit operator self-registration, and restores a saved session through the profile endpoint.

## Verified ML artifacts

- The QPSO full-data XGBoost model at `data/Phase_7_XGBoost_Model_Development/XGBoost_QPSO_FullData_Model.json` loads as `XGBRegressor`. Its 28 runtime feature names exactly match `Operational_XGBoost_QPSO_Deployment_Metadata.json`.
- Its target is `Consumer_Total_MomentaryFuel` in `kg/s`. The report records 4.20% pooled WAPE on the independent chronological test set; that test set was not used for training or QPSO tuning.
- The verified model is an operational fuel-rate model, not a direct voyage-total model. Its feature vector includes measured total shaft power, seabed depth, bearing, speed over ground and 24 contemporaneous weather/ocean features.
- The three MLP `.joblib` files are actual trained `MLPRegressor` models, with matching per-vessel feature and target scalers—not merely preprocessing artifacts. Their trained feature counts are Poseidon 16, Triton 17 and Ceto 17. They are vessel-specific research baselines, not cargo-vessel models.
- Per-vessel XGBoost baseline and QPSO models also load, with feature names corresponding to their vessel-specific notebook schemas. They do not establish cargo-vessel generalization.
- The Phase 8 Cell 64 input template contains three segment rows but leaves the operational model-feature cells blank; its metadata says actual segment predictions were not generated because measurements were not supplied.
- The Phase 8 Cell 67 readiness report records zero connected features, zero verified units, and no operational AIS/GNSS, engine, hydrographic or weather sources. Cell 70 marks `Prediction_Eligible` false and the readiness gate blocked.
- Cell 69 documents 27 feature units but leaves cargo-vessel unit compatibility unvalidated and flags `Weather_WindSpeed10M` as ambiguous. Cell 66 likewise says cargo-vessel data and external validation are absent.
- Cell 56 proves artifact inference can reproduce stored outputs, but all 100 sampled records were classified `INSUFFICIENT_POWER_HISTORY` and `NOT_FOR_VOYAGE_OPTIMIZATION`. This does not clear the operational readiness gate.
- The prediction API remains HTTP 503 until validated contemporaneous inputs and cargo-vessel readiness requirements are met; it must not convert the frontend's seven voyage parameters into fabricated values for the 28-feature model.

## Research status

- Phase 8 reports simulated optimization inputs and marks real cargo-vessel, AIS, weather and navigation validation pending.
- Phase 9 contains pilot benchmark artifacts and is explicitly non-statistical.
- The backend stores real records only; it does not replay or present simulated pilot results as operational benchmark data.

## Integrated structure

The Django project is in `backend/` with modular apps for accounts, vessels, cargo, voyages, routes, predictions, accounting, weather, AIS, optimization, benchmarks, reports and dashboard.

## Functional scope and limitations

- Operator registration validates unique username/email and Django password rules, creates a non-staff/non-superuser account, and issues a JWT. Anonymous authentication endpoints are rate limited.
- Vessel, cargo and voyage CRUD are backed by MySQL models. Voyage assignments apply vessel availability, cargo capacity and draft checks.
- Dashboard, accounting summaries and record listings derive values only from persisted records; empty collections and aggregates remain empty/zero.
- Fuel prediction and route planning return explicit unavailable responses until their missing operational feature mapping and genuine route-data integration are available.
- AIS and weather APIs expose persisted records; no external source is configured and no ingestion data is fabricated.
- Optimization submission does not execute the Phase 8 research algorithms. Its output is explicitly marked failed/unavailable rather than a fabricated solution. Phase 9 pilot results are not exposed as operational benchmarks.
- Report and benchmark APIs list persisted records; report generation/export and full algorithm experiment execution remain incomplete.
- The account model does not yet implement organization-level data isolation or a full user/access administration UI. Registered accounts are ordinary operators.

## Database state

The implementation migrations create schema only. It inserts no users, vessels, cargo, voyages, predictions, AIS, weather, accounting, optimization or benchmark records.

## Remaining dependencies

- Live MySQL credentials
- Complete 28-feature operational mapping for the XGBoost model
- Verified cargo-vessel generalization
- Operationally connected and unit-verified shaft-power, navigation, hydrographic and time/location-aligned weather measurements, including adequate shaft-power history
- Fuel price and fuel-specific emission factor reference data
- Route, AIS and weather providers
- Real feasible vessel-voyage optimization inputs
- Production-grade role/organization authorization, audit logging, report generation/export and external-data ingestion
- Executable production optimization implementations and validated real-world benchmark inputs
