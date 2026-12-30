import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { FlaskConical, Play, RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { BackendChart } from '../components/ui/BackendChart';
import { FormField, inputBaseClass } from '../components/ui/FormField';
import { StateView } from '../components/ui/StateView';
import { useApp } from '../context/AppContext';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { THEME_COLORS, UI_BUTTON_OUTLINE, UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { ResearchOptimizationAlgorithm, SimulatedResearchRun } from '../types/fleet';

const ALGORITHMS: ResearchOptimizationAlgorithm[] = ['QIEA', 'MO-QPSO', 'NSGA-II', 'GA', 'PSO'];

export const ResearchOptimizationDemoPage: React.FC = () => {
  const { addToast } = useApp();
  const [runs, setRuns] = useState<SimulatedResearchRun[]>([]);
  const [selectedRun, setSelectedRun] = useState<SimulatedResearchRun | null>(null);
  const [result, setResult] = useState<ApiResult<SimulatedResearchRun[]> | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [algorithm, setAlgorithm] = useState<ResearchOptimizationAlgorithm>('MO-QPSO');
  const [populationSize, setPopulationSize] = useState('12');
  const [maxIterations, setMaxIterations] = useState('10');
  const [randomSeed, setRandomSeed] = useState('20261208');

  const loadRuns = useCallback(async () => {
    setLoading(true);
    const response = await fleetApi.listSimulatedResearchRuns();
    setResult(response);
    const items = response.ok && Array.isArray(response.data) ? response.data : [];
    setRuns(items);
    setSelectedRun((current) => current ? items.find((item) => item.id === current.id) || current : items[0] || null);
    setLoading(false);
  }, []);

  useEffect(() => { void loadRuns(); }, [loadRuns]);

  const chart = useMemo(() => {
    if (!selectedRun?.solutions.length) return null;
    return {
      type: 'scatter' as const,
      data: { datasets: [{
        label: 'Simulated non-dominated solutions',
        data: selectedRun.solutions.map((solution) => ({ x: solution.durationHours, y: solution.fuelConsumptionKg })),
        backgroundColor: THEME_COLORS.chart.fuelConsumption,
        pointRadius: 6,
      }] },
      options: { responsive: true, maintainAspectRatio: false, scales: { x: { title: { display: true, text: 'Duration (hours)' } }, y: { title: { display: true, text: 'Fuel (kg)' } } } },
    };
  }, [selectedRun]);

  const handleRun = async (event: React.FormEvent) => {
    event.preventDefault();
    const population = Number(populationSize);
    const iterations = Number(maxIterations);
    const seed = Number(randomSeed);
    if (!Number.isInteger(population) || population < 4 || population > 40 || !Number.isInteger(iterations) || iterations < 2 || iterations > 100 || population * iterations > 500 || !Number.isInteger(seed) || seed < 0 || seed > 4294967295) {
      addToast({ type: 'error', title: 'Invalid demo configuration', message: 'Use population 4–40, iterations 2–100, no more than 500 total evaluations, and an integer seed.' });
      return;
    }
    setSubmitting(true);
    const response = await fleetApi.runSimulatedResearch({ algorithm, populationSize: population, maxIterations: iterations, randomSeed: seed });
    setSubmitting(false);
    if (!response.ok || !response.data) {
      addToast({ type: 'error', title: 'Research demo failed', message: response.error || 'The simulated algorithm could not complete.' });
      return;
    }
    setSelectedRun(response.data);
    setRuns((previous) => [response.data!, ...previous.filter((run) => run.id !== response.data!.id)]);
    addToast({ type: 'success', title: 'Simulated research run completed', message: `${algorithm} returned ${response.data.solutions.length} non-dominated solutions from the simulated fleet.` });
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Research Optimization Demo" description="Compare algorithms using a simulated fleet. Your saved voyages stay unchanged." actions={<button type="button" onClick={() => void loadRuns()} className={UI_BUTTON_OUTLINE}><RefreshCw className="h-4 w-4" aria-hidden="true" />Refresh</button>} />

      <section className="rounded-lg border border-amber-400/60 bg-amber-50 p-4 text-sm text-amber-950 dark:bg-amber-950/30 dark:text-amber-100">
        <div className="flex items-center gap-2 font-bold"><FlaskConical className="h-4 w-4" aria-hidden="true" />Simulated fleet</div>
        <p className="mt-1">These six voyages and five vessels are examples. Do not use these results for real sailing decisions.</p>
      </section>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <section className={`${UI_CARD} p-5`}>
          <h2 className="mb-4 text-xl font-semibold">Algorithm configuration</h2>
          <form onSubmit={handleRun} className="space-y-4">
            <FormField id="research-algorithm" label="Algorithm">
              <select id="research-algorithm" value={algorithm} onChange={(event) => setAlgorithm(event.target.value as ResearchOptimizationAlgorithm)} className={inputBaseClass}>
                {ALGORITHMS.map((item) => <option key={item} value={item}>{item}</option>)}
              </select>
            </FormField>
            <FormField id="research-population" label="Population / swarm size">
              <input id="research-population" type="number" min="4" max="40" value={populationSize} onChange={(event) => setPopulationSize(event.target.value)} className={inputBaseClass} />
            </FormField>
            <FormField id="research-iterations" label="Generations / iterations">
              <input id="research-iterations" type="number" min="2" max="100" value={maxIterations} onChange={(event) => setMaxIterations(event.target.value)} className={inputBaseClass} />
            </FormField>
            <FormField id="research-seed" label="Random seed">
              <input id="research-seed" type="number" min="0" value={randomSeed} onChange={(event) => setRandomSeed(event.target.value)} className={inputBaseClass} />
            </FormField>
            <p className="text-xs text-[var(--text-secondary)]">Four minimized objectives: fuel, CO2, cost and duration. At most 500 objective evaluations per synchronous run.</p>
            <button type="submit" disabled={submitting} className={UI_BUTTON_PRIMARY}><Play className="h-4 w-4" aria-hidden="true" />{submitting ? 'Running research algorithm…' : 'Run simulated algorithm'}</button>
          </form>
        </section>

        <div className="space-y-4 xl:col-span-2">
          <BackendChart title="Simulated Pareto trade-off" subtitle="Non-dominated fuel and duration values from the selected research run" state={loading ? 'loading' : result && !result.ok ? 'error' : selectedRun ? 'success' : 'empty'} hasData={Boolean(selectedRun?.solutions.length)} config={chart} emptyTitle="No simulated run selected" emptyDescription="Run a simulation to compare plans." errorMessage={result?.error} onRetry={() => void loadRuns()} />
          <section className={`${UI_CARD} p-5`}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-lg font-semibold">Research run archive</h2>
              <select aria-label="Select simulated research run" value={selectedRun?.id || ''} onChange={(event) => setSelectedRun(runs.find((run) => run.id === event.target.value) || null)} className={inputBaseClass}>
                <option value="">Select a simulated run</option>
                {runs.map((run) => <option key={run.id} value={run.id}>{run.algorithm} · {new Date(run.createdAt).toLocaleString()}</option>)}
              </select>
            </div>
            {selectedRun ? <>
              <div className="mt-3 grid grid-cols-2 gap-3 text-sm md:grid-cols-3">
                <div><span className="text-[var(--text-secondary)]">Classification</span><p className="font-bold text-amber-700">{selectedRun.dataClassification}</p></div>
                <div><span className="text-[var(--text-secondary)]">Evaluations</span><p className="font-semibold">{selectedRun.provenance.actualObjectiveEvaluations}</p></div>
                <div><span className="text-[var(--text-secondary)]">Pareto solutions</span><p className="font-semibold">{selectedRun.solutions.length}</p></div>
              </div>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead><tr className="border-b border-[var(--border-color)] text-[var(--text-secondary)]"><th className="py-2 pr-3">#</th><th className="py-2 pr-3">Fuel kg</th><th className="py-2 pr-3">CO2 kg</th><th className="py-2 pr-3">Cost INR</th><th className="py-2 pr-3">Duration h</th><th className="py-2">Simulated assignments</th></tr></thead>
                  <tbody>{selectedRun.solutions.map((solution) => <tr key={solution.solutionIndex} className="border-b border-[var(--border-color)] align-top"><td className="py-2 pr-3">{solution.solutionIndex}</td><td className="py-2 pr-3">{solution.fuelConsumptionKg.toLocaleString()}</td><td className="py-2 pr-3">{solution.co2EmissionsKg.toLocaleString()}</td><td className="py-2 pr-3">{solution.currency} {solution.voyageCost.toLocaleString()}</td><td className="py-2 pr-3">{solution.durationHours.toFixed(1)}</td><td className="py-2">{solution.assignments.map((assignment) => `${assignment.voyageId}→${assignment.vesselId}`).join(', ')}</td></tr>)}</tbody>
                </table>
              </div>
            </> : <StateView compact state={loading ? 'loading' : result && !result.ok ? 'error' : 'empty'} emptyTitle="No simulated research run available" emptyDescription="Run an algorithm to create a clearly labeled demo archive." errorMessage={result?.error} onRetry={() => void loadRuns()} />}
          </section>
        </div>
      </div>
    </div>
  );
};
