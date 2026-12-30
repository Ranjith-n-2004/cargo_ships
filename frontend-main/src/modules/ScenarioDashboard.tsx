import React, { useState } from 'react';
import { useScenario } from '../hooks/useScenario';
import { UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';

const metrics = { fuel: 'Fuel (kg)', co2: 'CO2 (kg)', cost: 'Cost (INR)', hours: 'Ship hours' };
const keys = Object.keys(metrics) as (keyof typeof metrics)[];
const number = new Intl.NumberFormat('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function ScenarioDashboard() {
  const { plans, selected, recommended, useModel, totals, rows, ml, setInspectedPlan,
    accountingSource, setAccountingSource, navigate } = useScenario();
  const [metric, setMetric] = useState<keyof typeof metrics>('fuel');
  const bars = useModel
    ? rows.map(row => ({ label: row.label, value: row[metric], active: true }))
    : plans.map((plan, i) => ({
        label: (i + 1) + '. ' + plan.assignments.map(a => a.voyage + ' / ' + a.name).join(', '),
        value: plan[metric], active: plan === selected,
      }));
  const maximum = Math.max(0, ...bars.map(b => b.value));
  return <section aria-label="Scenario analytics" className={UI_CARD + ' space-y-4 p-5 text-sm'}>
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h2 className="text-xl font-semibold">{totals ? 'Latest estimates' : 'Plan a voyage'}</h2>
        {totals && <p className="text-[var(--text-secondary)]">Run again after changing saved data.</p>}
      </div>
      {ml && selected && <label>Dashboard source
        <select className={inputBaseClass} value={accountingSource}
          onChange={e => setAccountingSource(e.target.value as 'fleet' | 'voyage')}>
          <option value="fleet">Fleet plan / constant rates</option>
          <option value="voyage">Voyage / XGBoost</option>
        </select>
      </label>}
    </div>
    {totals ? <>
      <p className="font-semibold">{useModel ? 'Experimental XGBoost / ' + ml?.voyage + ' / ' + ml?.vessel :
        (selected === recommended ? 'Recommended' : 'Selected') + ' constant-rate plan / ' +
        selected?.assignments.map(a => a.voyage + ' / ' + a.name).join(', ')}</p>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {keys.map(k => <button type="button" key={k} aria-pressed={metric === k} onClick={() => setMetric(k)}
          className={'rounded-lg border p-3 text-left ' + (metric === k ? 'border-teal-500 bg-teal-500/10' : 'border-[var(--border-color)]')}>
          <span>{metrics[k]}</span>
          <strong className="block text-lg tabular-nums break-words">{number.format(totals[k])}</strong>
        </button>)}
      </div>
      <div className="flex flex-wrap gap-2 justify-between">
        <h3 className="font-semibold">{metrics[metric]} by {useModel ? 'segment' : 'fleet plan'}</h3>
        {!useModel && <span>{plans.filter(p => p.pareto).length} Pareto / {plans.length} feasible plans</span>}
      </div>
      <div className="max-h-64 overflow-auto space-y-2" aria-label={metrics[metric] + ' comparison'}>
        {bars.map((bar, i) => {
          const content = <>
            <span className="flex justify-between gap-3"><span>{bar.label}</span><strong className="tabular-nums">{number.format(bar.value)}</strong></span>
            <span className="mt-1 block h-2.5 rounded-full bg-[var(--border-color)]">
              <span className={'block h-full rounded-full ' + (bar.active ? 'bg-teal-500' : 'bg-blue-400')}
                style={{ width: (maximum ? bar.value / maximum * 100 : 0) + '%' }} />
            </span>
          </>;
          return useModel ? <div key={i}>{content}</div> :
            <button key={i} type="button" className="w-full p-1 text-left" aria-pressed={bar.active} onClick={() => setInspectedPlan(i)}>{content}</button>;
        })}
      </div>
      <p className="text-[var(--text-secondary)]">Choose a metric above to change the chart.{!useModel && ' Select a bar to inspect that plan without changing assignments.'}</p>
    </> : <p>Compare vessel options or estimate fuel use for a saved voyage.</p>}
    <div className="flex flex-wrap gap-2">
      <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('optimization')}>Compare fleet plans</button>
      <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('fuel-prediction')}>Open fuel model</button>
      {totals && <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('emissions-cost')}>View accounting</button>}
    </div>
  </section>;
}
