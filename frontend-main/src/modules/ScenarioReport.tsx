import React, { useState } from 'react';
import { Download } from 'lucide-react';
import { useScenario } from '../hooks/useScenario';
import { useApp } from '../context/AppContext';
import { apiClient } from '../services/apiClient';
import { UI_BUTTON_PRIMARY, UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';

export function ScenarioReport() {
  const { plans, selected, recommended, useModel, totals, rows, ml, fleetPriority, inspectedPlan,
    setInspectedPlan, accountingSource, setAccountingSource, navigate } = useScenario();
  const { fleetSnapshot } = useApp();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const source = useModel ? 'voyage' : 'fleet';
  const weather = ml?.segments[0]?.weather?.mode;
  const context = useModel
    ? 'Weather: ' + (weather === 'replay' ? 'historical replay' : weather === 'forecast' ? 'Open-Meteo forecast' : 'omitted') + '. Segment speeds use the saved voyage plan.'
    : [selected === recommended ? 'Recommended (' + fleetPriority + ')' : 'Selected alternative',
       selected?.pareto ? 'Exact Pareto plan' : 'Dominated plan',
       'Retained by ' + (selected?.foundBy.join(' and ') || 'neither search'), 'Seed ' + fleetSnapshot?.seed].join(' / ');

  async function download() {
    setBusy(true);
    setError('');
    try {
      const res = await apiClient.request<Blob>('/reports/scenario-pdf/', {
        method: 'POST', responseType: 'pdf', body: { source, context, rows }, timeoutMs: 30000,
      });
      if (!res.ok || !(res.data instanceof Blob)) {
        setError(res.error || 'Could not generate the PDF.');
        return;
      }
      const link = document.createElement('a');
      link.href = URL.createObjectURL(res.data);
      link.download = 'green-fleet-' + source + '-' + new Date().toISOString().slice(0, 10) + '.pdf';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    } finally {
      setBusy(false);
    }
  }

  return <section className={UI_CARD + ' space-y-4 p-5 text-sm'}>
    <h2 className="text-xl font-semibold">Scenario report</h2>
    {totals ? <>
      <fieldset disabled={busy} className="grid gap-3 sm:grid-cols-2">
        {selected && ml && <label>Report source
          <select className={inputBaseClass} value={accountingSource} onChange={e => setAccountingSource(e.target.value as 'fleet' | 'voyage')}>
            <option value="fleet">Fleet plan</option><option value="voyage">XGBoost voyage</option>
          </select>
        </label>}
        {useModel ? <p>{ml?.voyage} / {ml?.vessel} / XGBoost</p> :
          <label>Report plan
            <select className={inputBaseClass} value={inspectedPlan ?? 'best'} onChange={e => setInspectedPlan(e.target.value === 'best' ? null : Number(e.target.value))}>
              <option value="best">Recommended ({fleetPriority})</option>
              {plans.map((p, i) => <option value={i} key={i}>{i+1}. {p.assignments.map(a => a.voyage + ' / ' + a.name).join(', ')}</option>)}
            </select>
          </label>}
      </fieldset>
      {useModel && <p>{context}</p>}
      {!useModel && <p>{selected?.assignments.map(a => a.voyage + ' / ' + a.name).join(', ')}</p>}
      <p className="font-semibold tabular-nums">Fuel {totals.fuel.toFixed(2)} kg / Cost INR {totals.cost.toFixed(2)} / CO2 {totals.co2.toFixed(2)} kg / {totals.hours.toFixed(2)} ship hours</p>
      <p>The PDF includes the current session estimate, itemized calculations and assumptions. Operational report filters apply below.</p>
      <button type="button" className={UI_BUTTON_PRIMARY} disabled={busy} onClick={download}>
        <Download size={16} />{busy ? 'Generating PDF...' : 'Download PDF'}
      </button>
      {error && <p role="alert">{error}</p>}
    </> : <>
      <p>Run a fleet comparison or a voyage prediction in this session to generate a PDF.</p>
      <div className="flex flex-wrap gap-2">
        <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('optimization')}>Compare fleet plans</button>
        <button className={UI_BUTTON_OUTLINE} onClick={() => navigate('fuel-prediction')}>Open fuel model</button>
      </div>
    </>}
  </section>;
}
