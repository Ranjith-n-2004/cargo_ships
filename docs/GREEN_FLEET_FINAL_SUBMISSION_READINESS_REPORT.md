# Green Fleet Final Submission Readiness Report

**Date:** 2026-12-09  
**Status:** Local research prototype ready for demonstration. Operational fuel prediction, navigation and optimization are not enabled. No deployment was performed.

## Readiness summary

| Area | Verified status |
|---|---|
| Research models | Full-data QPSO XGBoost artifact is available for its 28-feature schema. FuelCast evaluation is not cargo-vessel validation. The per-vessel and MLP artifacts have incompatible schemas and are not deployment choices. |
| Fuel prediction API | Authenticated readiness reports all 28 feature statuses. Prediction POST remains HTTP 503 until data, alignment, units, shaft power and cargo applicability are validated. |
| Research optimization API | Separate authenticated `/api/optimization/research-runs/` runs the original Phase 9 algorithms on the saved synthetic dataset and stores results as `SIMULATED`. The live `/api/optimization/runs/` POST remains HTTP 503 and creates no run. |
| Routes | Operational route POST remains HTTP 503. The research summary exposes only the saved provisional Port Everglades–Nassau evaluation; port access intersects land and port-to-port navigable distance is unknown. |
| Accounting | Empty state does not invent totals or currency. Pure calculation helper requires sourced, unit-qualified, time-valid price/factor data, but no such reference source or persistence workflow is configured. |
| Frontend | Readiness, live-blocked and research-demo views are separate. Empty operational data stays empty. Typecheck, frontend tests and production build passed. |
| Database | New `optimization.0002_simulatedresearchrun` migration adds isolated simulated-run history. Migration was not applied to the development database. Django tests created and destroyed their isolated test database; no business records were seeded. |

## Actual research algorithms reused

`backend/optimization/research_service.py` reads the Phase 9 notebook and saved Phase 9/Phase 8 research artifacts. It executes the allowlisted original algorithm cells from `notebooks/experiments/Phase_9_Benchmarking_and_Performance_Evaluation.ipynb`: notebook code cells 9–13 (zero-based indices 8–12), covering NSGA-II, GA, PSO, QIEA and MO-QPSO. Shared evaluator definitions and NSGA-II helpers are extracted from the notebook's shared evaluator cell. This is an adapter around the notebook implementation, not replacement algorithms.

The common decision vector assigns one feasible simulated vessel option to each of six simulated voyages. The adapter validates the saved dataset's simulated marker, source assignment/objective agreement, Phase 8 capacity/draft/wind/wave feasibility, finite four-objective output (fuel, CO2, cost and duration), assignments and Pareto non-dominance. Output records carry algorithm, notebook/data provenance, seed/configuration, evaluation count and `SIMULATED` classification. Temporary notebook outputs are redirected outside the repository and discarded. Synchronous demo configuration is capped at 500 objective evaluations.

The Phase 9 problem has 23 feasible vessel-voyage options and 1,500 total combinations. It is synthetic and low-discrimination: the saved results report highly similar/two-point archives and do not contain full runtime or per-generation convergence evidence. This demonstration is evidence that the implementations execute on their research problem; it is not operational fleet advice or a statistically conclusive algorithm comparison.

## Files changed

The current uncommitted worktree includes the earlier approved readiness slice and this integration. Principal files are:

- Backend: `backend/optimization/research_service.py`, `models.py`, `urls.py`, `tests.py`, and migration `migrations/0002_simulatedresearchrun.py`; plus benchmark, route, accounting, dashboard and prediction views/tests/services.
- Frontend: shared API/types and app/sidebar; fuel readiness, research optimization, live optimization, route, benchmark, dashboard and accounting modules; workflow and page tests.
- Documentation: root `README.md`, `docs/IMPLEMENTATION_PLAN.md`, `docs/PROJECT_SUBMISSION_READINESS_AUDIT.md`, model integration audit and model/notebook registry.

The readiness and model registry files were already present in the worktree at the beginning of this integration. No notebook, trained model or dataset was modified.

## Verification executed

| Command/check | Result |
|---|---|
| `backend: ..\myenv\Scripts\python.exe manage.py test --verbosity 1` | Passed: 34 tests, isolated test DB created and destroyed; Django system check clean. |
| `frontend-main: npm run lint` | Passed: `tsc --noEmit`. |
| `frontend-main: npm test -- --reporter=dot` | Passed: 9 files, 43 tests. Non-failing test output includes React `act(...)` notices and unsupported canvas context notice. |
| `frontend-main: npm run build` | Passed: Vite production build. Warnings remain for `__dirname` under native config loading and a 756.28 kB minified JS chunk. |
| `backend: ..\myenv\Scripts\python.exe manage.py check` | Passed: no issues. |
| `backend: ..\myenv\Scripts\python.exe manage.py makemigrations --check --dry-run` | Passed: no changes detected. This check does not apply migrations. |
| `git diff --check` | Passed after all report edits; no whitespace errors. |

Tests exercise all five actual notebook algorithms through the research adapter, feasibility and Pareto checks, API separation, route/accounting/prediction readiness and frontend workflows. The full backend suite used Django's test database. No frontend browser session against a running backend, real-provider integration or live data API smoke test was run.

## Database and startup

Use the PowerShell setup in the root [README](../README.md). From the repository root, create/activate a Python environment and install `requirements.txt`, copy `backend/.env.example` to `backend/.env` and set a private development secret. Start Django from `backend` with:

```powershell
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

In another terminal, start the React app:

```powershell
cd frontend-main
npm ci
$env:VITE_API_BASE_URL = "http://127.0.0.1:8000/api"
npm run dev
```

Migrations create schema only. They do not create demonstration business records. A local account may be registered through the UI.

## Teacher demonstration workflow

1. Sign in and inspect Dashboard, Vessels, Cargo and Voyages; empty operational state is expected on a clean database.
2. Open Route Planning and review the provisional research summary and its land-intersection limitation. The operational planner remains blocked.
3. Open Fuel Prediction and review all 28 readiness statuses. The operational prediction endpoint remains HTTP 503.
4. Open **Research Demo (Simulated)**, select QIEA, MO-QPSO, NSGA-II, GA or PSO, then run with the displayed synthetic Phase 9 problem. Review the `SIMULATED` label, four objectives, assignments, Pareto chart and provenance.
5. Open Benchmarking to review saved simulated metrics; missing runtime/convergence values stay unrecorded.
6. Open Accounting to show that no totals are available without sourced reference data.

## Remaining blockers

- No validated, connected engine/shaft-power and environmental providers, aligned timestamps/positions, or verified unit/provenance mapping for the 28 inputs.
- No cargo-vessel holdout dataset or cargo applicability validation for fuel models.
- No configured, approved current fuel-price or fuel-specific emissions-factor reference source.
- No validated navigable route data, bathymetry and navigation constraints. The saved candidate fails land-access screening.
- Live optimization remains blocked until validated operational fuel/accounting inputs and cargo/route feasibility are available.
- Phase 9 algorithm benchmark evidence is low-discrimination and lacks complete timing/convergence and repeated-seed significance analysis.
- No browser-based startup smoke run was performed. Production build and API view tests are not equivalent to validation against live providers.

These blockers are why the project is suitable as a local research/demo prototype, but not as an operational fleet decision system.
