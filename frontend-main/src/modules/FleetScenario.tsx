import React, { useEffect, useState } from 'react';
import { apiClient } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';
import { FleetTradeoffs } from './FleetTradeoffs';
import { useApp } from '../context/AppContext';
import type { Voyage, Scenario } from '../types/fleet';

export function FleetScenario() {
  const [voyages, setVoyages] = useState<Voyage[]>([]);
  const [fuels, setFuels] = useState<string[]>([]);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState('');
  const { fleetSnapshot: result, setFleetSnapshot, setInspectedPlan, setAccountingSource } = useApp();
  const previous = result?.inputs;
  const [page, setPage] = useState(0);
  useEffect(() => {
    let active = true;
    void Promise.all([fleetApi.listVoyages(), fleetApi.listVessels()]).then(([v, ships]) => {
      if (!active) return;
      setBusy(false);
      if (!Array.isArray(v.data) || !Array.isArray(ships.data)) {
        setError(v.error || ships.error || 'Unable to load fleet.');
        return;
      }
      setVoyages(v.data.filter(item => item.status === 'Planned'));
      setFuels([...new Set(ships.data.map(ship => ship.fuelType))]);
    });
    return () => { active = false; };
  }, []);

  function clear() {
    setInspectedPlan(null);
    setFleetSnapshot(null);
    setError('');
    setPage(0);
  }
  async function run(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const voyageIds = data.getAll('voyages').map(String);
    clear();
    if (!voyageIds.length) return setError('Select at least one planned voyage.');
    const assumptions = Object.fromEntries(fuels.map(f => [f, {
      price: String(data.get('price-' + f)), factor: String(data.get('factor-' + f)),
    }]));
    setBusy(true);
    try {
      const response = await apiClient.request<Scenario>('/optimization/fleet-scenario/', {
        method: 'POST', body: { voyageIds, fuels: assumptions, seed: data.get('seed') }, timeoutMs: 30000,
      });
      if (response.ok && response.data) {
        setFleetSnapshot({ ...response.data, inputs: { voyageIds, fuels: assumptions } });
        setAccountingSource('fleet');
      }
      else setError(response.error || 'Unable to compare assignments.');
    } finally {
      setBusy(false);
    }
  }

  return <section className={UI_CARD + ' space-y-4 p-5 text-sm text-[var(--text-primary)]'}>
    <h2 className="text-xl font-semibold">Saved fleet comparison</h2>
    <p>Compare up to 10 planned voyages and 1,500 possible assignments. Your saved assignments stay unchanged.</p>
    <details>
      <summary className="cursor-pointer font-semibold">How estimates are calculated</summary>
      <p className="mt-2">We compare QIEA and MO-QPSO with an exact search. Each vessel is reserved until the delivery deadline. Estimates use the lower of planned and service speed, plus fixed base and auxiliary fuel rates. Weather, repositioning and port time are excluded.</p>
    </details>
    {!busy && !error && (!voyages.length || !fuels.length) && <p>Register a vessel and a planned voyage with cargo and segments.</p>}
    {voyages.length > 0 && fuels.length > 0 && <form onSubmit={run} onChange={clear}>
      <fieldset disabled={busy} className="space-y-3">
        <legend className="font-semibold">Planned voyages</legend>
        {voyages.map(v => <label className="block" key={v.id}>
          <input type="checkbox" name="voyages" value={v.id} defaultChecked={previous ? previous.voyageIds.includes(String(v.id)) : voyages.length === 1} /> {v.voyageId} / {v.originPort} to {v.destinationPort} / {v.cargoIds.length} cargo records / {v.segments.length} segments
        </label>)}
        <p>Check the price and emissions factor for each fuel before comparing.</p>
        {fuels.map(f => <div key={f} className="grid gap-3 sm:grid-cols-2">
          <label>{f} price (INR/kg)<input required className={inputBaseClass} name={'price-' + f} type="number" step="any" min="0.000001" defaultValue={previous?.fuels[f]?.price ?? 80} /></label>
          <label>{f} emissions (kg CO2/kg fuel)<input required className={inputBaseClass} name={'factor-' + f} type="number" step="any" min="0.000001" defaultValue={previous?.fuels[f]?.factor ?? 3} /></label>
        </div>)}
        <details>
          <summary className="cursor-pointer">Advanced options</summary>
          <label className="block">Random seed
          <input className={inputBaseClass} name="seed" type="number" min="0" max="4294967295" required defaultValue={result?.seed ?? 20261208} />
          </label>
        </details>
        <button type="submit" className={UI_BUTTON_PRIMARY}>{busy ? 'Comparing...' : 'Compare assignments'}</button>
      </fieldset>
    </form>}
    {error && <p role="alert">{error}</p>}
    {result && <div className="space-y-3" aria-live="polite">
      <p>These results reflect the last comparison. Run it again after changing fleet records. Download a PDF in Reports before refreshing or signing out.</p>
      <p className="font-semibold">{result.plans.length === 0 ? 'No feasible assignments' : result.plans.length === 1 ? 'One feasible plan. No alternative to compare.' : result.plans.length + ' feasible plans / ' + result.plans.filter(p => p.pareto).length + ' Pareto plans'}</p>
      {result.plans.length > 0 && <>
        <FleetTradeoffs plans={result.plans} />
        <details className="space-y-2">
          <summary className="cursor-pointer font-semibold">Algorithm comparison</summary>
        <div className="grid gap-3 sm:grid-cols-2">
          {Object.entries(result.searches).map(([name, run]) => (
            <div key={name} className="rounded border border-[var(--border-color)] p-3">
              <h3 className="font-semibold">{name}</h3>
              <p>{run.evaluations} evaluations / {run.uniqueFeasible} distinct feasible plans / {run.archiveSize} retained</p>
              <p>Exact Pareto plans recovered {result.plans.filter(p => p.pareto && p.foundBy.includes(name)).length} of {result.plans.filter(p => p.pareto).length}</p>
            </div>
          ))}
        </div>
        <p>Each search retains its own non-dominated plans. The exact column checks all feasible plans.</p>
        </details>
      </>}
      {result.plans.length > 0 && <div className="overflow-x-auto">
        <table className="w-full text-right tabular-nums whitespace-nowrap">
          <thead><tr><th className="text-left">Assignments</th><th>Fuel kg</th><th>CO2 kg</th><th>Cost INR</th><th>Ship hours</th><th>Exact Pareto</th><th>Retained by</th></tr></thead>
          <tbody>{result.plans.slice(page * 10, page * 10 + 10).map((plan, i) => <tr className="border-t border-[var(--border-color)]" key={i}>
            <td className="text-left py-2">{plan.assignments.map(a => <div key={a.voyage}>{a.voyage} → {a.vessel} ({a.name})</div>)}</td>
            {[plan.fuel, plan.co2, plan.cost, plan.hours].map((value, j) => <td className="pl-3" key={j}>{value.toFixed(2)}</td>)}
            <td>{plan.pareto ? 'Yes' : 'No'}</td><td className="pl-3">{plan.foundBy.join(', ') || 'Neither'}</td>
          </tr>)}</tbody>
        </table>
        {result.plans.length > 10 && <div className="flex gap-4">
          <button disabled={!page} onClick={() => setPage(page - 1)}>Previous</button>
          <span>Page {page + 1} of {Math.ceil(result.plans.length / 10)}</span>
          <button disabled={(page + 1) * 10 >= result.plans.length} onClick={() => setPage(page + 1)}>Next</button>
        </div>}
      </div>}
      {result.scheduleConflicts > 0 && <p>Excluded {result.scheduleConflicts} plans due to overlapping vessel schedules.</p>}
      {result.rejected.map(r => <p key={r.voyage + '/' + r.vessel}>{r.voyage} / {r.vessel} — {r.reason}</p>)}
    </div>}
  </section>;
}
