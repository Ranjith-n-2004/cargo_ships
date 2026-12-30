import React, { useState } from 'react';
import { apiClient } from '../services/apiClient';
import { UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';

const fields = [
  ['shaftPowerW', 'Total shaft power (W)', 15000000],
  ['depthM', 'Sea-floor depth (m)', 100],
  ['bearingDeg', 'Bearing (degrees)', 90],
  ['speedMps', 'Speed over ground (m/s)', 12],
  ['hours', 'Duration (hours)', 10],
  ['price', 'Assumed price (INR/kg)', 80],
  ['factor', 'Assumed emissions (kg CO2/kg fuel)', 3],
] as const;

type Estimate = { rate: number; fuel: number; cost: number; co2: number };

export function ManualFuel() {
  const [result, setResult] = useState<Estimate | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  function clear() {
    setResult(null);
    setError('');
  }
  async function predict(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    clear();
    setBusy(true);
    try {
      const response = await apiClient.request<Estimate>('/predictions/fuel/manual/', { method: 'POST', body });
      if (response.ok && response.data) setResult(response.data);
      else setError(response.error || 'Prediction unavailable.');
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={predict} onChange={clear} className={UI_CARD + ' p-5 space-y-4 text-sm text-[var(--text-primary)]'}>
      <h2 className="text-xl font-semibold">Manual fuel prediction</h2>
      <p>Enter four readings to estimate the fuel rate without weather data. Duration, price and emissions factor determine the totals.</p>
      <fieldset disabled={busy} className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {fields.map(([key, label, value]) => (
          <label key={key}>{label}
            <input className={inputBaseClass} name={key} type="number" required step="any"
              min={0} max={key === 'bearingDeg' ? 360 : undefined} defaultValue={value} />
          </label>
        ))}
      </fieldset>
      <button type="submit" disabled={busy} className={UI_BUTTON_PRIMARY}>{busy ? 'Predicting...' : 'Predict fuel'}</button>
      {error && <p role="alert">{error}</p>}
      {result && <div aria-live="polite" className="space-y-2">
        <p className="text-lg font-semibold">Predicted rate {result.rate.toFixed(6)} kg/s</p>
        <p>Assuming this rate stays constant throughout the selected duration</p>
        <div className="grid gap-2 sm:grid-cols-3 font-semibold tabular-nums">
          <span>Fuel {result.fuel.toFixed(2)} kg</span>
          <span>Cost INR {result.cost.toFixed(2)}</span>
          <span>CO2 {result.co2.toFixed(2)} kg</span>
        </div>
      </div>}
    </form>
  );
}
