# Cargo Ship Fuel Consumption and Emissions Analysis

This project organizes data sources and supports analysis of cargo-ship fuel
consumption, emissions, vessel specifications, and related environmental data.

## Project contents

- `check_fuelcast.py` and the other root-level Python scripts: dataset checks
  and data-source discovery/download helpers.
- `notebooks/`: exploratory data-loading work.
- `data/metadata/` and `reports/`: dataset inventories, source notes, and
  documentation.
- `requirements.txt`: Python dependencies.

## Setup

Create and activate a Python virtual environment, then install the listed
dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Dataset files and generated results are not included in this repository. Some
datasets may have separate access or licensing requirements; review their
source documentation before downloading or redistributing them.
