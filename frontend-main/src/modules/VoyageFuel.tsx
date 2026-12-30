import React, { useState } from 'react';
import { apiClient } from '../services/apiClient';
import { UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';
import { useApp } from '../context/AppContext';
import type { Voyage, VoyageEstimateSnapshot as Prediction } from '../types/fleet';

export function VoyageFuel({ voyages }: { voyages: Voyage[] }) {
  const [id, setId] = useState('');
  const voyage = voyages.find(v => v.id === id);
  return (
    <section className={UI_CARD + ' p-5 space-y-4 text-sm text-[var(--text-primary)]'}>
      <h2 className="text-xl font-semibold">Voyage fuel prediction (XGBoost)</h2>
      <p>Cargo vessel accuracy is unverified. These estimates use planned speed and any weather readings from the start of each segment.</p>
      <label className="block">Voyage for ML prediction
        <select className={inputBaseClass} value={id} onChange={e => setId(e.target.value)}>
          <option value="">Choose a saved voyage</option>
          {voyages.map(v => <option key={v.id} value={v.id}>{v.voyageId} / {v.vesselName} / {v.originPort} to {v.destinationPort}</option>)}
        </select>
      </label>
      {voyage && (voyage.vesselId && voyage.segments.length
        ? <SegmentForm key={JSON.stringify(voyage)} voyage={voyage} />
        : <p>Assign a vessel and add a segment in Voyage Management.</p>)}
    </section>
  );
}

function SegmentForm({ voyage }: { voyage: Voyage }) {
  const { setVoyageEstimate, setAccountingSource, navigate } = useApp();
  const [result, setResult] = useState<Prediction | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  function clear() {
    setResult(null);
    setError('');
  }
  async function predict(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const segments = voyage.segments.map(({ segmentOrder }) => ({
      segmentOrder, shaftPowerW: data.get('power' + segmentOrder),
      depthM: data.get('depth' + segmentOrder), bearingDeg: data.get('bearing' + segmentOrder),
    }));
    clear();
    setBusy(true);
    try {
      const response = await apiClient.request<Prediction>('/predictions/fuel/voyage/', {
        method: 'POST', timeoutMs: 30000, body: { weatherMode: data.get('weatherMode'), voyageId: voyage.id, segments, price: data.get('price'), factor: data.get('factor') },
      });
      if (response.ok && response.data) {
        setResult(response.data);
        setVoyageEstimate(response.data);
        setAccountingSource('voyage');
      }
      else setError(response.error || 'Prediction unavailable.');
    } finally {
      setBusy(false);
    }
  }
  const field = (name: string, label: string, value: number, max?: number) => (
    <label>{label}<input className={inputBaseClass} type="number" required step="any" min={0} max={max} name={name} defaultValue={value} /></label>
  );
  return (
    <form onSubmit={predict} onChange={clear}>
      <fieldset disabled={busy} className="space-y-4">
        <label className="block">Weather source
          <select className={inputBaseClass} name="weatherMode" defaultValue="none">
            <option value="none">No weather (four inputs)</option>
            <option value="replay">Historical replay (saved route weather)</option>
            <option value="forecast">Open-Meteo forecast (eight days)</option>
          </select>
        </label>
        <p>Replay uses the latest archived day for the route at the same UTC hour. Forecast sends departure port coordinates to <a className="underline" href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo</a>. Missing inputs stay blank.</p>
        {voyage.segments.map(s => (
          <div key={s.segmentOrder}>
            <h3 className="font-semibold">Segment {s.segmentOrder} / {s.originWaypoint} to {s.destinationWaypoint}</h3>
            <p className="mb-2">{s.distanceNm} nm at {s.plannedSpeedKnots} kn ({(s.plannedSpeedKnots * 1852 / 3600).toFixed(2)} m/s)</p>
            <div className="grid sm:grid-cols-3 gap-3">
              {field('power' + s.segmentOrder, 'Shaft power (W)', 15000000)}
              {field('depth' + s.segmentOrder, 'Sea-floor depth (m)', 100)}
              {field('bearing' + s.segmentOrder, 'Bearing (degrees)', 90, 360)}
            </div>
          </div>
        ))}
        <div className="grid sm:grid-cols-2 gap-3">
          {field('price', 'Assumed price (INR/kg)', 80)}
          {field('factor', 'Assumed emissions (kg CO2/kg fuel)', 3)}
        </div>
        <button type="submit" className={UI_BUTTON_PRIMARY}>{busy ? 'Predicting...' : 'Predict voyage fuel'}</button>
      </fieldset>
      {error && <p role="alert">{error}</p>}
      {result && <div aria-live="polite" className="mt-4 space-y-2 tabular-nums">
        {result.segments.map(s => <div key={s.segmentOrder}>
          <p>Segment {s.segmentOrder} / {s.rate.toFixed(6)} kg/s for {s.hours.toFixed(2)} h / {s.fuel.toFixed(2)} kg</p>
          {s.weather && <p>{s.weather.mode === 'replay' ? 'Historical replay' : 'Open-Meteo forecast'} / {s.weather.port} / {s.weather.time.slice(0,16).replace('T',' ')} UTC / Wave height {s.weather.waveHeight} m
            {s.weather.temperature != null && ' / Air ' + s.weather.temperature + ' \u00b0C'} / {s.weather.count} of 24 weather inputs</p>}
        </div>)}
        <p className="font-semibold">Total {result.hours.toFixed(2)} h / Fuel {result.fuel.toFixed(2)} kg / Cost INR {result.cost.toFixed(2)} / CO2 {result.co2.toFixed(2)} kg</p>
        <button type="button" className="font-semibold underline" onClick={() => {
          setAccountingSource('voyage');
          navigate('emissions-cost');
        }}>View voyage accounting</button>
      </div>}
    </form>
  );
}
