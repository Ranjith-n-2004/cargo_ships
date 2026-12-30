import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { inputBaseClass } from '../components/ui/FormField';
import type { FleetPlan, FleetPriority } from '../types/fleet';

const metrics = { fuel: 'Fuel (kg)', co2: 'CO2 (kg)', cost: 'Cost (INR)', hours: 'Ship hours' };
type Metric = keyof typeof metrics;
const keys = Object.keys(metrics) as Metric[];
const fmt = (value: number) => value.toLocaleString('en-IN', { maximumFractionDigits: 2 });
const name = (plan: FleetPlan) => plan.assignments.map(a => a.voyage + ' → ' + a.name + ' (' + a.vessel + ')').join(', ');

function range(plans: FleetPlan[], key: Metric) {
  const values = plans.map(p => p[key]);
  const min = Math.min(...values);
  const max = Math.max(...values);
  return { min, max, span: max - min };
}

export function recommend(plans: FleetPlan[], priority: FleetPriority) {
  const front = plans.filter(p => p.pareto);
  if (!front.length) return null;
  const bounds = keys.map(k => range(front, k));
  // Minimax avoids giving three votes to correlated fuel, cost and emissions.
  const regret = (p: FleetPlan) => Math.max(...keys.map((k, i) =>
    bounds[i].span ? (p[k] - bounds[i].min) / bounds[i].span : 0));
  const score = (p: FleetPlan) => priority === 'balanced' ? regret(p) : p[priority];
  return front.sort((a, b) => score(a) - score(b) || regret(a) - regret(b) || a.hours - b.hours || a.fuel - b.fuel)[0];
}

export function FleetTradeoffs({ plans }: { plans: FleetPlan[] }) {
  const { fleetPriority, setFleetPriority, inspectedPlan: inspect, setInspectedPlan: setInspect, navigate, setAccountingSource } = useApp();
  const [metric, setMetric] = useState<Exclude<Metric, 'hours'>>('fuel');

  const best = recommend(plans, fleetPriority);
  if (!best) return null;
  const chosen = plans[inspect ?? -1] ?? best;
  const x = range(plans, 'hours');
  const y = range(plans, metric);
  const position = (v: number, axis: typeof x) => axis.span ? 100 * (v - axis.min) / axis.span : 50;
  return <section className="space-y-4 rounded-xl border border-[var(--border-color)] p-4 text-sm text-[var(--text-primary)]">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <h3 className="text-lg font-semibold">Fleet Pareto comparison</h3>
      <label>Recommendation priority
        <select className={inputBaseClass} value={fleetPriority} onChange={e => {
          setFleetPriority(e.target.value as FleetPriority);
          setInspect(null);
        }}>
          <option value="balanced">Balanced</option>
          <option value="fuel">Lowest fuel</option>
          <option value="co2">Lowest CO2</option>
          <option value="cost">Lowest cost</option>
          <option value="hours">Shortest total time</option>
        </select>
      </label>
    </div>
    <div className="rounded-lg border-l-4 border-emerald-500 bg-[var(--bg-elevated)] p-3">
      <p className="font-semibold">Recommended for this scenario</p>
      <p className="my-1 text-base font-semibold">{name(best)}</p>
      <p>{fleetPriority === 'balanced'
        ? 'Balanced minimizes the largest relative gap from the best value across all four Pareto ranges.'
        : 'Minimizes ' + metrics[fleetPriority].toLowerCase() + ' among exact Pareto plans.'} Saved assignments stay unchanged.</p>
    </div>
    <div className="flex flex-wrap items-center justify-between gap-3">
      <label>Vertical axis
        <select className={inputBaseClass} value={metric} onChange={e => setMetric(e.target.value as typeof metric)}>
          <option value="fuel">Fuel (kg)</option><option value="co2">CO2 (kg)</option><option value="cost">Cost (INR)</option>
        </select>
      </label>
      <div className="flex flex-wrap gap-3 text-xs">
        <span><span className="text-emerald-500">●</span> Pareto</span>
        <span><span className="text-gray-400">●</span> Dominated</span>
        <span><span className="text-amber-500">★</span> Recommended</span>
      </div>
    </div>
    <div role="group" aria-label="Select a plan by ship hours and vertical axis value" className="relative mx-5 ml-24 mb-9 mt-6 h-52">
      {(y.span ? [0, .25, .5, .75, 1] : [.5]).map(f =>
        <div key={f} className="absolute w-full border-t border-[var(--border-color)]" style={{ bottom: f * 100 + '%' }}>
          <span className="absolute right-full -translate-y-1/2 pr-4 text-xs tabular-nums">{fmt(y.min + f * y.span)}</span>
        </div>)}
      {(x.span ? [0, .5, 1] : [.5]).map(f =>
        <div key={f} className="absolute h-full border-l border-dashed border-[var(--border-color)]" style={{ left: f * 100 + '%' }}>
          <span className="absolute top-full -translate-x-1/2 whitespace-nowrap pt-4 text-xs">{fmt(x.min + f * x.span)} h</span>
        </div>)}
      {plans.map((p, i) => <button key={i} type="button" aria-pressed={chosen === p}
        title={name(p) + ' / ' + fmt(p.hours) + ' h / ' + fmt(p[metric]) + ' ' + metrics[metric]}
        aria-label={'Inspect plan ' + (i + 1) + ' ' + name(p)}
        onClick={() => setInspect(i)}
        className="absolute flex h-8 w-8 -translate-x-1/2 translate-y-1/2 items-center justify-center rounded-full focus-visible:outline-2"
        style={{ left: position(p.hours, x) + '%', bottom: position(p[metric], y) + '%', zIndex: chosen === p ? 4 : best === p ? 3 : p.pareto ? 2 : 1 }}>
        <span className={'flex items-center justify-center rounded-full ' + (p === best ? 'h-6 w-6 bg-amber-400 text-black' : p.pareto ? 'h-4 w-4 bg-emerald-500' : 'h-3 w-3 bg-gray-400') + (p === chosen ? ' ring-2 ring-cyan-500 ring-offset-2' : '')}>{p === best ? '★' : ''}</span>
      </button>)}
    </div>
    <p className="text-center text-xs">Total ship hours · Lower values are better on both axes</p>
    <label className="block">Inspect plan
      <select className={inputBaseClass} value={plans.indexOf(chosen)} onChange={e => setInspect(Number(e.target.value))}>
        {plans.map((p, i) => <option value={i} key={i}>{i + 1}. {name(p)}</option>)}
      </select>
    </label>
    <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
      {keys.map(k => <div className="rounded-lg bg-[var(--bg-elevated)] p-3" key={k}>
        <p>{metrics[k]}</p><strong className="text-lg tabular-nums">{fmt(chosen[k])}</strong>
        {chosen !== best && <p className="text-xs">{chosen[k] > best[k] ? '+' : ''}{fmt(chosen[k] - best[k])} vs recommended</p>}
      </div>)}
    </div>
    <p>{chosen.pareto ? 'Exact Pareto plan' : 'Dominated plan'} · Retained by {chosen.foundBy.join(' and ') || 'neither search'}.</p>
    <button type="button" className="font-semibold underline" onClick={() => {
      setAccountingSource('fleet');
      navigate('emissions-cost');
    }}>View plan accounting</button>
  </section>;
}
