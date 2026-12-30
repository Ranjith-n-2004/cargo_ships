# Green Fleet Management System

A local Django and React prototype for vessel, cargo, voyage, weather/AIS, fuel-readiness, accounting and research optimization workflows. Live fuel prediction, live route generation and live optimization remain blocked until validated operational data sources are configured.

## Local startup (PowerShell)

Use the project Python environment if already created. Otherwise create one and install the repository requirements:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Configure Django and migrate the schema. Migrations create tables only; they do not add sample business records:

```powershell
Copy-Item backend\.env.example backend\.env
# Edit backend\.env and set a private DJANGO_SECRET_KEY for local development.
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

In another PowerShell window:

```powershell
cd frontend-main
npm ci
$env:VITE_API_BASE_URL = "http://127.0.0.1:8000/api"
npm run dev
```

Open the Vite URL, register a local account, then sign in. You can also configure the backend base URL in Settings. The Django API is at `http://127.0.0.1:8000/api/`; schema and Swagger are at `/api/schema/` and `/api/docs/`.

## Teacher demonstration workflow

Follow the [mini-project demo guide](docs/MINI_PROJECT_DEMO.md) for sample inputs, expected totals and model evaluation results.

1. Open Dashboard and the vessel/cargo/voyage pages. These read the development database; empty pages remain empty until you enter records.
2. Open Route Planning. The live planner stays disabled. Review the saved Port Everglades–Nassau AIS research evaluation, marked provisional; its port access has land intersections and navigable port-to-port distance is not established.
3. Open Fuel Prediction. Run fuel evaluation on the saved chronological test set and use Voyage estimate for a separate constant-rate scenario. Review the 28 required feature statuses. Operational prediction is unavailable and its POST API remains HTTP 503.
4. Open **Research Demo (Simulated)**. Choose QIEA, MO-QPSO, NSGA-II, GA or PSO, then run the Phase 9 benchmark. The results use the repository's six synthetic voyages and five synthetic vessels, and are marked `SIMULATED` throughout.
5. Inspect the simulated Pareto scatter, four objective values, vessel assignments and notebook/dataset/configuration provenance. These are research demonstrations, not live fleet recommendations.
6. Open Benchmarking to inspect saved Phase 9 measurements. Missing runtime or convergence values are shown as unrecorded.
7. Accounting remains empty until an approved, sourced fuel price and emission factor are available. No example prices, factors or operational totals are inserted.

## Verification

Run backend tests from `backend`:

```powershell
..\.venv\Scripts\python.exe manage.py test
```

Run frontend checks from `frontend-main`:

```powershell
npm run lint
npm test
npm run build
```

The `ResearchOptimizationDemoPage` uses the original selected Phase 9 notebook cells. Its temporary CSV/report files are directed to an OS temporary directory and removed after execution. `SimulatedResearchRun` uses a separate migration/table; applying migrations does not seed records.

## Readiness limits

- The 28-feature XGBoost artifact predicts fuel rate in kg/s, but verified operational feature acquisition and cargo-vessel validation are absent.
- No validated shaft-power or bathymetry source is connected; AIS/weather mappings still have unit and time-alignment gaps.
- Route research is provisional and does not establish safe navigable port-to-port geometry.
- Accounting has no configured source for current fuel prices or approved fuel-specific emission factors.
- Research benchmark inputs and optimization results are explicitly simulated.

See [the implementation plan](docs/IMPLEMENTATION_PLAN.md), [the readiness audit](docs/PROJECT_SUBMISSION_READINESS_AUDIT.md), and [the final submission report](docs/GREEN_FLEET_FINAL_SUBMISSION_READINESS_REPORT.md) for detail.
