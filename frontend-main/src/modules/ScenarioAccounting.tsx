import React from 'react';
import { useScenario } from '../hooks/useScenario';
import { UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';


const amount = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2, minimumFractionDigits: 2 });
const rate = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 6 });

export function ScenarioAccounting() {
  const { plans, selected, useModel, totals, rows, ml, fleetPriority, inspectedPlan,
    setInspectedPlan, accountingSource, setAccountingSource, navigate } = useScenario();

  return <section className={UI_CARD + ' p-5 space-y-4 text-sm text-[var(--text-primary)]'}>
    <h2 className="text-xl font-semibold">Scenario accounting</h2>
    <p>Latest estimates in this session. Prices and emission factors are assumptions. These totals stay separate from operational records.</p>
    <div className="flex gap-2 flex-wrap">
      <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('optimization')}>Compare fleet plans</button>
      <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('fuel-prediction')}>Predict voyage fuel</button>
    </div>
    {selected && ml && <label className="block">Calculation source
      <select className={inputBaseClass} value={accountingSource} onChange={e => setAccountingSource(e.target.value as 'fleet' | 'voyage')}>
        <option value="fleet">Fleet plan / constant rates</option>
        <option value="voyage">Voyage / XGBoost</option>
      </select>
    </label>}
    {totals ? <>
      {useModel ? <h3 className="font-semibold">Experimental XGBoost estimate / {ml?.voyage}</h3> :
        <label className="block">Fleet plan / constant rates
          <select className={inputBaseClass} value={inspectedPlan ?? 'best'}
            onChange={e => setInspectedPlan(e.target.value === 'best' ? null : Number(e.target.value))}>
            <option value="best">Recommended ({fleetPriority})</option>
            {plans.map((plan, i) => <option key={i} value={i}>{i + 1}. {plan.assignments.map(a => a.voyage + ' / ' + a.name).join(', ')}</option>)}
          </select>
        </label>}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4" aria-live="polite">
        {['Fuel (kg)', 'Fuel cost (INR)', 'CO2 (kg)', 'Ship hours'].map((label, i) =>
          <div key={label} className="bg-[var(--bg-elevated)] p-3 rounded-lg">
            <p>{label}</p>
            <strong className="text-xl tabular-nums">{amount.format([totals.fuel, totals.cost, totals.co2, totals.hours][i])}</strong>
          </div>)}
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-right whitespace-nowrap tabular-nums">
          <thead><tr><th className="text-left">Voyage / vessel</th>
            {['Fuel type','Hours','Fuel kg','INR/kg','Cost INR','kg CO2/kg','CO2 kg'].map(h => <th className="pl-4" key={h}>{h}</th>)}
          </tr></thead>
          <tbody>{rows.map(r => <tr key={r.label} className="border-t border-[var(--border-color)]">
            <td className="text-left py-2">{r.label}<br />{r.name}</td><td>{r.fuelType}</td>
            <td>{amount.format(r.hours)}</td><td>{amount.format(r.fuel)}</td><td>{rate.format(r.price)}</td>
            <td>{amount.format(r.cost)}</td><td>{rate.format(r.factor)}</td><td>{amount.format(r.co2)}</td>
          </tr>)}</tbody>
        </table>
      </div>
      <p>Each row multiplies fuel mass by the price and the CO2 factor separately. Totals use unrounded values.</p>
    </> : <p>Run a fleet comparison or voyage prediction to view estimates here.</p>}
  </section>;
}
