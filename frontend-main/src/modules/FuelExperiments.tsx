import React, { useState } from 'react';
import { apiClient } from '../services/apiClient';
import { UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';
import type { Vessel, Voyage } from '../types/fleet';

interface Evaluation {
  featureCount: number;
  metrics: { name: string; count: number; mae: number; rmse: number; r2: number | null }[];
  examples: { name: string; actual: number; predicted: number }[];
}

export function FuelEvaluation() {
  const [result, setResult] = useState<Evaluation | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function run() {
    setBusy(true);
    setError('');
    setResult(null);
    try {
      const response = await apiClient.request<Evaluation>('/predictions/fuel/evaluation/');
      if (response.ok && response.data?.metrics?.length) setResult(response.data);
      else setError(response.error || 'Test results unavailable.');
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className={UI_CARD + ' p-5 space-y-4 text-sm text-[var(--text-primary)]'}>
      <h2 className="text-xl font-semibold">Fuel model evaluation</h2>
      <p>Compare predictions with measured fuel use on cruise and offshore support vessels.</p>
      <button className={UI_BUTTON_PRIMARY} disabled={busy} onClick={run}>{busy ? 'Evaluating...' : 'Run fuel evaluation'}</button>
      {error && <p role="alert">{error}</p>}
      {result && <div className="overflow-x-auto space-y-3" aria-live="polite">
        <table className="w-full text-right tabular-nums whitespace-nowrap">
          <caption className="text-left mb-2">Test errors across {result.featureCount} input features</caption>
          <thead><tr><th className="text-left">Dataset</th><th>Rows</th><th>MAE (kg/s)</th><th>RMSE (kg/s)</th><th>R²</th></tr></thead>
          <tbody>{result.metrics.map(m => <tr key={m.name} className="border-t border-[var(--border-color)]">
            <td className="text-left py-2">{m.name}</td><td>{m.count.toLocaleString()}</td>
            <td>{m.mae.toFixed(5)}</td><td>{m.rmse.toFixed(5)}</td><td>{m.r2?.toFixed(5) ?? '-'}</td>
          </tr>)}</tbody>
        </table>
        <h3 className="font-semibold">First test reading per vessel (kg/s)</h3>
        {result.examples.map(e => <p key={e.name}>{e.name} &middot; Measured {e.actual.toFixed(5)} / Predicted {e.predicted.toFixed(5)}</p>)}
      </div>}
    </section>
  );
}

export function estimateVoyage(voyage: Voyage, vessel: Vessel) {
  if (voyage.vesselId !== vessel.id || !voyage.segments.length ||
      !(vessel.baseFuelRateKgPerHour > 0 && vessel.auxFuelRateKgPerHour >= 0)) return null;
  let hours = 0;
  for (const segment of voyage.segments) {
    if (!(segment.distanceNm > 0 && segment.plannedSpeedKnots > 0)) return null;
    hours += segment.distanceNm / segment.plannedSpeedKnots;
  }
  const kg = hours * (Number(vessel.baseFuelRateKgPerHour) + Number(vessel.auxFuelRateKgPerHour));
  return Number.isFinite(kg) ? { hours, kg } : null;
}

export function VoyageEstimate({ voyages, vessels }: { voyages: Voyage[]; vessels: Vessel[] }) {
  const [id, setId] = useState('');
  const [price, setPrice] = useState('');
  const [factor, setFactor] = useState('');
  const voyage = voyages.find(v => v.id === id);
  const vessel = vessels.find(v => v.id === voyage?.vesselId);
  const result = voyage && vessel && estimateVoyage(voyage, vessel);
  return (
    <section className={UI_CARD + ' p-5 space-y-4 text-sm text-[var(--text-primary)]'}>
      <h2 className="text-xl font-semibold">Voyage estimate</h2>
      <p>This scenario assumes constant base and auxiliary rates. It ignores weather, load changes and port time. It runs separately from XGBoost and saves no accounting entries.</p>
      <label className="block">Saved voyage
        <select className={inputBaseClass} value={id} onChange={e => setId(e.target.value)}>
          <option value="">Choose a voyage</option>
          {voyages.map(v => <option key={v.id} value={v.id}>{v.voyageId} / {v.originPort} to {v.destinationPort}</option>)}
        </select>
      </label>
      {!result && <p>Assign a vessel and add at least one segment with distance and speed in Voyage Management.</p>}
      {result && vessel && <div key={vessel.id} className="space-y-3">
        <p>{vessel.name} / {vessel.fuelType} &middot; Base {vessel.baseFuelRateKgPerHour} + auxiliary {vessel.auxFuelRateKgPerHour} kg/h</p>
        <div className="grid sm:grid-cols-2 gap-3">
          <label>Assumed price (INR/kg)
            <input type="number" min="0" step="any" className={inputBaseClass} value={price} onChange={e => setPrice(e.target.value)} />
          </label>
          <label>Assumed emissions (kg CO2/kg fuel)
            <input type="number" min="0" step="any" className={inputBaseClass} value={factor} onChange={e => setFactor(e.target.value)} />
          </label>
        </div>
        <div aria-live="polite" className="grid sm:grid-cols-2 gap-3 font-semibold tabular-nums">
          <p>Travel time {result.hours.toFixed(2)} h</p>
          <p>Fuel {result.kg.toFixed(2)} kg</p>
          <p>Fuel cost {Number(price) > 0 ? 'INR ' + (result.kg * Number(price)).toFixed(2) : 'requires a positive price'}</p>
          <p>CO2 {Number(factor) > 0 ? (result.kg * Number(factor)).toFixed(2) + ' kg' : 'requires a positive factor'}</p>
        </div>
      </div>}
    </section>
  );
}
