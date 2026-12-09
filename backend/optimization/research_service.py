"""Run the project's original Phase 9 algorithms on its labeled simulated dataset.

The benchmark implementations remain in their authored notebook cells. This
adapter supplies the common problem context, executes only the audited algorithm
cells, and redirects each cell's report/CSV writes into a temporary directory.
"""

import ast
from contextlib import redirect_stdout
from functools import lru_cache
import io
import json
import math
import re
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "experiments" / "Phase_9_Benchmarking_and_Performance_Evaluation.ipynb"
DATA_ROOT = PROJECT_ROOT / "data" / "Phase_9_Benchmarking"
PHASE8_ROOT = PROJECT_ROOT / "data" / "Phase_8_Voyage_Accounting" / "Cell_101_QIEA_Fleet_Problem"
OBJECTIVES = ["Fuel_kg", "CO2_kg", "Cost_INR", "Duration_hours"]
ALGORITHM_CELLS = {"NSGA-II": 8, "GA": 9, "PSO": 10, "QIEA": 11, "MO-QPSO": 12}
ALGORITHM_LABELS = {
    "NSGA-II": "NSGA-II",
    "GA": "Multi-objective Genetic Algorithm",
    "PSO": "Particle Swarm Optimization",
    "QIEA": "Discrete Quantum-inspired Evolutionary Algorithm",
    "MO-QPSO": "Multi-objective Quantum-behaved Particle Swarm Optimization",
}


class ResearchOptimizationError(ValueError):
    """An invalid or unsuccessful simulated research optimization request."""


@lru_cache(maxsize=1)
def _load_notebook():
    try:
        return json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ResearchOptimizationError("The audited Phase 9 algorithm notebook is unavailable or invalid.") from exc


def _load_problem():
    problem_file = DATA_ROOT / "Cell_03_Common_Benchmark_Problem" / "Cell_03_Benchmark_Problem_Definition.json"
    assignments_file = DATA_ROOT / "Cell_03_Common_Benchmark_Problem" / "Cell_03_Common_Benchmark_Assignments.csv"
    normalization_file = DATA_ROOT / "Cell_07_Corrected_Objective_Normalization" / "Cell_07_Corrected_Normalization_Report.json"
    fleet_file = PHASE8_ROOT / "Cell_101_Fleet.csv"
    voyages_file = PHASE8_ROOT / "Cell_101_Voyages.csv"
    try:
        problem = json.loads(problem_file.read_text(encoding="utf-8"))
        normalization = json.loads(normalization_file.read_text(encoding="utf-8"))
        assignments = pd.read_csv(assignments_file)
        fleet = pd.read_csv(fleet_file)
        voyages = pd.read_csv(voyages_file)
    except (OSError, json.JSONDecodeError, pd.errors.ParserError) as exc:
        raise ResearchOptimizationError("The saved simulated benchmark dataset is incomplete.") from exc

    if problem.get("Input_Data_Type") != "SIMULATED_PHASE_8_FLEET_DATA" or problem.get("Real_World_Validation") is not False:
        raise ResearchOptimizationError("The benchmark dataset is not explicitly marked as simulated.")
    required = {"Voyage_ID", "Vessel_ID", *OBJECTIVES}
    if not required.issubset(assignments.columns) or assignments.empty:
        raise ResearchOptimizationError("The simulated benchmark assignment schema is incomplete.")
    if assignments.duplicated(["Voyage_ID", "Vessel_ID"]).any():
        raise ResearchOptimizationError("The simulated benchmark contains duplicate vessel-voyage options.")
    numeric = assignments[OBJECTIVES].to_numpy(dtype=float)
    if not np.isfinite(numeric).all() or (numeric < 0).any():
        raise ResearchOptimizationError("The simulated benchmark contains invalid objective values.")

    # Independently check the Phase 8 prevalidated feasibility inventory against
    # its source fleet and voyage constraints before any algorithm sees it.
    source_candidates_file = PHASE8_ROOT / "Cell_101_Feasible_Assignments.csv"
    try:
        candidates = pd.read_csv(source_candidates_file)
    except (OSError, pd.errors.ParserError) as exc:
        raise ResearchOptimizationError("The Phase 8 feasibility source inventory is unavailable.") from exc
    if not {"Voyage_ID", "Vessel_ID", "Feasible", "Cargo_t"}.issubset(candidates.columns):
        raise ResearchOptimizationError("The assignment inventory lacks its feasibility evidence.")
    if set(zip(assignments["Voyage_ID"].astype(str), assignments["Vessel_ID"].astype(str))) != set(zip(candidates["Voyage_ID"].astype(str), candidates["Vessel_ID"].astype(str))):
        raise ResearchOptimizationError("The Phase 9 benchmark assignments differ from the Phase 8 feasible options.")
    if not candidates["Feasible"].astype(bool).all():
        raise ResearchOptimizationError("The simulated assignment inventory contains infeasible rows.")
    checked = candidates.merge(voyages, on="Voyage_ID", how="left", suffixes=("", "_voyage"))
    checked = checked.merge(fleet, on="Vessel_ID", how="left", suffixes=("", "_vessel"))
    if checked[["Distance_nm", "Required_Draft_m", "Wind_ms", "Wave_m", "Max_Cargo_t", "Max_Draft_m", "Max_Wind_ms", "Max_Wave_m"]].isna().any().any():
        raise ResearchOptimizationError("The simulated feasibility source data do not cover every assignment.")
    feasible = (
        (checked["Max_Cargo_t"] >= checked["Cargo_t"])
        & (checked["Max_Draft_m"] >= checked["Required_Draft_m"])
        & (checked["Max_Wind_ms"] >= checked["Wind_ms"])
        & (checked["Max_Wave_m"] >= checked["Wave_m"])
    )
    if not bool(feasible.all()):
        raise ResearchOptimizationError("The saved simulated assignment inventory failed its source feasibility checks.")
    objective_check = assignments.merge(candidates[["Voyage_ID", "Vessel_ID", *OBJECTIVES]], on=["Voyage_ID", "Vessel_ID"], suffixes=("_benchmark", "_source"))
    if any(not np.allclose(objective_check[f"{name}_benchmark"], objective_check[f"{name}_source"], rtol=1e-10, atol=1e-8) for name in OBJECTIVES):
        raise ResearchOptimizationError("Phase 9 objective values do not match the Phase 8 simulated source inventory.")

    if not {"Total_Voyage_Lower_Bounds", "Total_Voyage_Upper_Bounds", "Hypervolume_Reference_Point"}.issubset(normalization):
        raise ResearchOptimizationError("The Phase 9 objective normalization artifact is incomplete.")
    return assignments, normalization, problem


def _common_namespace(assignments, normalization):
    frame = assignments[["Voyage_ID", "Vessel_ID", *OBJECTIVES]].copy()
    frame["Voyage_ID"] = frame["Voyage_ID"].astype(str)
    frame["Vessel_ID"] = frame["Vessel_ID"].astype(str)
    voyage_ids = sorted(frame["Voyage_ID"].unique().tolist())
    options = [frame[frame["Voyage_ID"] == voyage].reset_index(drop=True) for voyage in voyage_ids]
    if not voyage_ids or any(group.empty for group in options):
        raise ResearchOptimizationError("At least one simulated voyage has no feasible assignment options.")

    namespace = {
        "np": np,
        "pd": pd,
        "json": json,
        "OBJECTIVES": OBJECTIVES,
        "benchmark_df": frame,
        "voyage_ids": voyage_ids,
        "options_by_voyage": options,
        "option_counts": [len(group) for group in options],
        "lower_bounds": np.array([normalization["Total_Voyage_Lower_Bounds"][name] for name in OBJECTIVES], dtype=float),
        "upper_bounds": np.array([normalization["Total_Voyage_Upper_Bounds"][name] for name in OBJECTIVES], dtype=float),
        "reference_point": np.array(normalization["Hypervolume_Reference_Point"], dtype=float),
    }
    notebook = _load_notebook()
    common_source = "".join(notebook["cells"][7]["source"])
    for node in ast.parse(common_source).body:
        if isinstance(node, ast.FunctionDef):
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(NOTEBOOK_PATH), "exec"), namespace)

    # Other Phase 9 cells share these exact NSGA sorting and metric functions.
    nsga_source = "".join(notebook["cells"][8]["source"])
    for node in ast.parse(nsga_source).body:
        if isinstance(node, ast.FunctionDef):
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(NOTEBOOK_PATH), "exec"), namespace)
    return namespace


def _replace_setting(source, name, value):
    updated, count = re.subn(rf"(?m)^{re.escape(name)} = .+$", f"{name} = {value!r}", source)
    if count != 1:
        raise ResearchOptimizationError(f"Could not safely configure the audited notebook setting {name}.")
    return updated


def run_research_optimization(algorithm, population_size=12, max_iterations=10, random_seed=20261208):
    if algorithm not in ALGORITHM_CELLS:
        raise ResearchOptimizationError("Unsupported research algorithm. Choose QIEA, MO-QPSO, NSGA-II, GA or PSO.")
    if isinstance(population_size, bool) or not isinstance(population_size, int) or not 4 <= population_size <= 40:
        raise ResearchOptimizationError("populationSize must be an integer from 4 through 40.")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or not 2 <= max_iterations <= 100:
        raise ResearchOptimizationError("maxIterations must be an integer from 2 through 100.")
    if population_size * max_iterations > 500:
        raise ResearchOptimizationError("populationSize × maxIterations must not exceed 500 for a synchronous demo run.")
    if isinstance(random_seed, bool) or not isinstance(random_seed, int) or not 0 <= random_seed <= 2**32 - 1:
        raise ResearchOptimizationError("randomSeed must be an integer between 0 and 4294967295.")

    assignments, normalization, problem = _load_problem()
    namespace = _common_namespace(assignments, normalization)
    namespace.update({"os": __import__("os"), "time": __import__("time"), "datetime": __import__("datetime").datetime, "timezone": __import__("datetime").timezone})
    cell_index = ALGORITHM_CELLS[algorithm]
    source = "".join(_load_notebook()["cells"][cell_index]["source"])
    with tempfile.TemporaryDirectory(prefix="green-fleet-research-") as output_directory:
        source = re.sub(r'(?m)^BASE_DIR = r"[^"]+"$', f"BASE_DIR = {Path(output_directory).as_posix()!r}", source)
        source = _replace_setting(source, "POPULATION_SIZE", population_size)
        source = _replace_setting(source, "MAX_GENERATIONS", max_iterations)
        source = _replace_setting(source, "RANDOM_SEED", random_seed)
        output = io.StringIO()
        try:
            with redirect_stdout(output):
                exec(compile(source, f"{NOTEBOOK_PATH}#cell-{cell_index + 1}", "exec"), namespace)
        except Exception as exc:
            raise ResearchOptimizationError(f"{algorithm} research execution failed: {exc}") from exc

    report = namespace.get("report", {})
    archive = namespace.get("archive", [])
    if not report.get("QIEA_Validation_Passed", report.get("MO_QPSO_Validation_Passed", report.get("NSGA_II_Validation_Passed", report.get("GA_Validation_Passed", report.get("PSO_Validation_Passed", False))))):
        raise ResearchOptimizationError(f"{algorithm} did not pass the Phase 9 archive and objective validation checks.")
    if not archive:
        raise ResearchOptimizationError(f"{algorithm} produced no feasible non-dominated research solutions.")

    solutions = []
    objective_matrix = []
    for index, item in enumerate(archive, start=1):
        decision = np.asarray(item["solution"], dtype=int)
        if not namespace["is_feasible"](decision):
            raise ResearchOptimizationError("The Phase 9 algorithm returned an infeasible assignment vector.")
        raw = np.asarray(item["raw_objectives"], dtype=float)
        normalized = np.asarray(item["normalized_objectives"], dtype=float)
        if raw.shape != (4,) or normalized.shape != (4,) or not np.isfinite(raw).all() or not np.isfinite(normalized).all():
            raise ResearchOptimizationError("The Phase 9 algorithm returned an invalid four-objective vector.")
        objective_matrix.append(normalized)
        solutions.append({
            "solutionIndex": index,
            "fuelConsumptionKg": float(raw[0]),
            "co2EmissionsKg": float(raw[1]),
            "voyageCost": float(raw[2]),
            "currency": "INR",
            "durationHours": float(raw[3]),
            "feasible": True,
            "assignments": [
                {"voyageId": str(row["Voyage_ID"]), "vesselId": str(row["Vessel_ID"])}
                for row in item["assignments"]
            ],
        })
    if any(namespace["dominates"](objective_matrix[j], objective_matrix[i]) for i in range(len(objective_matrix)) for j in range(len(objective_matrix)) if i != j):
        raise ResearchOptimizationError("The Phase 9 algorithm archive failed independent Pareto dominance validation.")

    return {
        "algorithm": algorithm,
        "algorithmName": ALGORITHM_LABELS[algorithm],
        "dataClassification": "SIMULATED",
        "operationalUse": False,
        "status": "Completed",
        "objectives": OBJECTIVES,
        "solutions": solutions,
        "provenance": {
            "notebook": "notebooks/experiments/Phase_9_Benchmarking_and_Performance_Evaluation.ipynb",
            "notebookCell": cell_index + 1,
            "dataset": "data/Phase_9_Benchmarking/Cell_03_Common_Benchmark_Problem/Cell_03_Common_Benchmark_Assignments.csv",
            "datasetType": problem["Input_Data_Type"],
            "realWorldValidation": False,
            "randomSeed": random_seed,
            "populationSize": population_size,
            "maxIterations": max_iterations,
            "objectiveEvaluationBudget": population_size * max_iterations,
            "actualObjectiveEvaluations": report.get("Actual_Objective_Evaluations"),
            "notebookValidationPassed": True,
        },
    }
