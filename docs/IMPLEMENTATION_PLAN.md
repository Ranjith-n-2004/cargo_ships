# Implementation Plan ? Green Fleet Submission Readiness

**Status:** Approved. Research/demo optimization integration and submission verification are implemented. Operational prediction, route planning and live optimization remain blocked pending verified providers and validation. See `GREEN_FLEET_FINAL_SUBMISSION_READINESS_REPORT.md` for executed checks.

## Goal

Make the existing local prototype honest, testable and demonstrable while preserving the approved XGBoost/MLP/QPSO/QIEA/MO-QPSO/NSGA-II/GA/PSO research architecture. Do not make research outputs look like live results. Keep the operational prediction 503 gate until data and model applicability requirements pass.

## Critical fixes

1. **Keep operational prediction gated.** Preserve `/api/predictions/fuel/` HTTP 503 until all required data, time/position alignment, shaft-power quality, unit/provenance and cargo-vessel validation gates pass. Diagnostic artifact inference must have a visibly separate service/result status.
2. **Replace the seven-field prediction assumption.** The UI submits vessel/voyage/segment identifiers and prediction intent. The backend reports field-specific readiness; provider-backed acquisition remains blocked. Do not ask an operator to manually type 28 features.
3. **Complete the 28-feature acquisition contract (blocked on sources).** Use `MODEL_AND_NOTEBOOK_REGISTRY.json` as the fixed order/units/source mapping. No provider adapter can be connected until documented engine/shaft-power, AIS, weather/ocean and bathymetry contracts are supplied. Require measured shaft power; never estimate it from planned speed. Fail closed when critical data is absent.
4. **Keep model schemas separate.** Use the full-data QPSO XGBoost artifact only for its 28-feature schema. Keep per-vessel MLP/XGBoost artifacts distinct, with their own preprocessing and target inverses. Do not expose a deployment MLP selection until a compatible trained model and cargo validation exist.
5. **Integrate fuel rate correctly.** Only integrate a valid sequence of kg/s predictions over measured sample times (irregular-time trapezoidal integration). Preserve gaps and reject insufficient intervals; do not multiply one instantaneous rate by a planned duration and call that a validated voyage total. No fixed 5/10/15-minute horizon.
6. **Prevent invalid accounting/optimization.** Do not write fuel cost/CO2 or submit a live optimization run unless fuel quantity, documented fuel type, current price/factor provenance and feasibility inputs are valid. Research algorithm results remain labelled simulated.

## High-priority improvements

1. **Feature service and readiness API contract:** readiness endpoint and structured feature statuses are implemented. Provider adapters, feature assembly and operational inference remain blocked until real provider contracts and cargo validation exist.
2. **Accounting reference data (not configured):** decide how documented fuel prices and fuel-specific emission factors are configured, including unit, currency, source, validity interval and provenance. The pure calculation helper validates explicit references but is not connected to a persistence/API path. Do not seed defaults or hardcode prices/factors.
3. **Optimization adapter:** the separate research endpoint executes original Phase 9 notebook cells against the explicitly simulated Phase 8 dataset. The live endpoint remains blocked until operational objective and feasibility inputs pass. Synchronous demo work is capped at 500 objective evaluations; no queue was added.
4. **Frontend:** prediction displays server readiness and exact blockers without manual feature entry. The separate research demo displays simulated results with provenance; route planning and accounting communicate blocked/empty states.
5. **Verification:** complete for the current implementation slice: full backend tests used Django's isolated test database; frontend typecheck, tests and production build passed. Django checks and migration drift check passed. Browser automation and live provider/API smoke tests remain unverified; see final report.
6. **Submission docs:** update root run guide and create final report with actual setup commands, capabilities, demo path, model limitations and exact verification results. Do not deploy.

## Optional enhancements

- Organization-scoped access controls and audit logs.
- Report export/generation APIs.
- More detailed prediction-history model/artifact provenance fields if the existing JSON payload is not sufficient.
- Live weather/AIS/bathymetry providers after service ownership, credentials, rate limits and data terms are confirmed.
- Statistical multi-seed Phase 9 benchmark repetitions and harder objective-conflict datasets.

## Research limitations to retain in the final product

- XGBoost test metrics are on three FuelCast vessels (Poseidon, Triton, Ceto), not cargo-vessel holdout data.
- The DataBio candidate is fishing-vessel data with L/h target and unverified density conversion; it is not a cargo model.
- The vessel-specific MLP and QPSO variants use incompatible 16/17-feature schemas.
- The 28-feature application data contract has 0 connected features and 0 verified units in Phase 8 audit results; wind speed source unit is ambiguous.
- Phase 8 optimization results use simulated inputs. Phase 9 pilot problem is low-discrimination, and repeated-seed significance analysis is absent.
- Existing route research has one provisional Port Everglades–Nassau path whose origin and destination access corridors intersect land; port-to-port navigable distance is not established.
- Phase 9 benchmark archive and convergence evidence is limited: all five algorithms report the same hypervolume and two-point archive on this low-discrimination synthetic problem; per-generation convergence history is not saved. Runtime is absent for NSGA-II.
- Accounting has no configured price or emission reference source.

## Implementation sequence and current state

### A. Confirm provider inputs and preserve a rollback point — pending external inputs

- Review the present prediction worktree diff with the owner.
- Confirm available AIS/engine/weather/bathymetry provider contracts, sample schemas, units and credentials configuration. Do not put secrets in source control or chat.
- Use a separate branch/commit or a clear patch series so rollback does not disturb unrelated owner changes.

### B. Backend readiness and acquisition — readiness done; acquisition blocked

- Implement provider interfaces, feature source/provenance objects, temporal/spatial matching and critical quality checks.
- Add tests using isolated fixture rows only; maintain 503 where real providers/data are absent.

### C. Safe model execution and fuel integration — helpers done; operational path blocked

- Keep diagnostic XGBoost service behind a diagnostic-only call path.
- Add operational batch inference only after the same request passes readiness gates; record artifact/version/schema.
- Integrate rates over valid irregular timestamps and test kg/s ? seconds = kg plus gaps and invalid intervals.

### D. Accounting and optimization — simulated research done; operational accounting/optimization blocked

- `POST /api/optimization/runs/` returns `LIVE_OPTIMIZATION_BLOCKED` HTTP 503 and writes no operational run.
- `/api/optimization/research-runs/` executes and stores the real Phase 9 QIEA, MO-QPSO, NSGA-II, GA and PSO algorithms against the saved simulated dataset. It validates source feasibility, output dimensions, feasibility and Pareto non-dominance; response/storage carries `SIMULATED` classification and notebook/data/config provenance.
- Reference-backed accounting and routing into a live optimizer remain blocked until approved sources exist.

### E. Frontend, tests and local demo — implemented; see final report for exact verification

- Update request types/form and display readiness state; retain authentication/API base URL.
- Backend checks/tests and frontend typecheck/tests/build have been run. Local browser startup/API smoke test is not claimed. Do not seed the real development database.
- Produce `GREEN_FLEET_FINAL_SUBMISSION_READINESS_REPORT.md` with files changed and truthful pass/fail/blockers.

## Approval checkpoint

The project owner approved proceeding. The key external dependency remains documented engine/shaft-power and environmental data sources plus cargo-vessel validation. No model, notebook or dataset artifact was changed. A schema-only migration was added for separated research demo history; the development database was not migrated or seeded during verification.

## Completed implementation slice

- Added authenticated `/api/predictions/fuel/readiness/` with all 28 model inputs, explicit source status, model artifact availability and operational blockers.
- Kept `/api/predictions/fuel/` prediction POST at HTTP 503.
- Replaced unsupported manual feature entry with a blocked readiness view and full feature inspection; no sample results are shown.
- Added a causal shaft-power quality gate and irregular-time kg/s-to-kg trapezoidal integration helper.
- Added a pure accounting calculation requiring explicit provenance, currency, validity interval and applicability timestamp. It is not connected to persistence or APIs.
- Added explicit price/factor units, prevented default currency and empty accounting/dashboard totals from appearing as measured operational results.
- Implemented research route summary only for the saved provisional path, with both land-intersecting port accesses and no navigable port-to-port distance. Operational route POST remains 503.
- Added saved Phase 9 benchmark fallback with `SIMULATED` classification; missing convergence/runtime fields remain null/unrecorded.
- Updated the root startup and teacher demonstration guide. The final report records exact test/build outcomes and remaining blockers.
