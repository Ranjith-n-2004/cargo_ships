"""Run from backend with python -m optimization.compare_phase9."""
from itertools import product

import numpy as np
import pandas as pd

from . import research_service as research


def main():
    data, _, _ = research._load_problem()
    groups = [list(group.itertuples(index=False)) for _, group in data.groupby("Voyage_ID")]
    totals = {
        tuple(row.Vessel_ID for row in choice):
        [sum(getattr(row, col) for row in choice) for col in research.OBJECTIVES]
        for choice in product(*groups)
    }
    matrix = np.array(list(totals.values()))
    front = {key for key, values in totals.items()
             if not ((matrix <= values).all(axis=1) & (matrix < values).any(axis=1)).any()}
    print(len(totals), 'assignments. Exact front:', len(front), flush=True)
    order = sorted(front, key=lambda key: totals[key][0])
    for k in order:
        print(k, totals[k], flush=True)
    rows = []
    for seed in range(20261208, 20261228):
        for name in research.ALGORITHM_CELLS:
            run = research.run_research_optimization(name, 12, 10, seed)
            assert run['provenance']['actualObjectiveEvaluations'] == 120
            found = set()
            for item in run['solutions']:
                key = tuple(a['vesselId'] for a in sorted(item['assignments'], key=lambda a: a['voyageId']))
                values = [item[k] for k in ('fuelConsumptionKg','co2EmissionsKg','voyageCost','durationHours')]
                np.testing.assert_allclose(values, totals[key], rtol=1e-9)
                found.add(key)
                rows.append(dict(seed=seed, algorithm=name, assignments=' '.join(key), exact_front=key in front,
                                 **dict(zip(research.OBJECTIVES,values))))
    out = research.PROJECT_ROOT / 'reports'
    results = pd.DataFrame(rows)
    results.to_csv(out / 'phase9_simulated_solutions.csv', index=False)
    exact = pd.DataFrame([dict(assignments=' '.join(k), **dict(zip(research.OBJECTIVES, totals[k]))) for k in order])
    exact.to_csv(out / 'phase9_exact_front.csv', index=False)
    hits = results.groupby(['algorithm','seed']).exact_front.sum()
    summary = pd.DataFrame({'runs':hits.groupby(level=0).size(), 'any_exact':(hits>0).groupby(level=0).sum(),
                            'complete_front':(hits==len(front)).groupby(level=0).sum()})
    for i, key in enumerate(order, 1):
        summary[f'point_{i}'] = results.assign(hit=results.assignments.eq(' '.join(key))).groupby('algorithm').hit.sum()
    print(summary.to_string())
    summary.to_csv(out / 'phase9_simulated_summary.csv')


if __name__ == '__main__':
    main()
