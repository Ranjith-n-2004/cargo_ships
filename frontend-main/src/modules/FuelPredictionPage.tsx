import React, { useCallback, useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { DataTable, DataTableColumn } from '../components/ui/DataTable';
import { StateView } from '../components/ui/StateView';
import { useApp } from '../context/AppContext';
import { resolveDataState } from '../hooks/useApiData';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { FuelPredictionReadiness, FuelPredictionResult, Vessel, Voyage } from '../types/fleet';

export const FuelPredictionPage: React.FC = () => {
  const { navigate, preferences } = useApp();
  const [vessels, setVessels] = useState<Vessel[]>([]);
  const [voyages, setVoyages] = useState<Voyage[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyResult, setHistoryResult] = useState<ApiResult<FuelPredictionResult[]> | null>(null);
  const [readinessResult, setReadinessResult] = useState<ApiResult<FuelPredictionReadiness> | null>(null);

  const loadDependencies = useCallback(async () => {
    setHistoryLoading(true);
    const [vesselsRes, voyagesRes, historyRes, readinessRes] = await Promise.all([
      fleetApi.listVessels(),
      fleetApi.listVoyages(),
      fleetApi.listFuelPredictions(),
      fleetApi.getFuelPredictionReadiness(),
    ]);
    setVessels(vesselsRes.ok && Array.isArray(vesselsRes.data) ? vesselsRes.data : []);
    setVoyages(voyagesRes.ok && Array.isArray(voyagesRes.data) ? voyagesRes.data : []);
    setHistoryResult(historyRes);
    setReadinessResult(readinessRes);
    setHistoryLoading(false);
  }, []);

  useEffect(() => { void loadDependencies(); }, [loadDependencies]);

  const rows = historyResult?.ok && Array.isArray(historyResult.data) ? historyResult.data : [];
  const historyState = resolveDataState(historyLoading, historyResult);
  const historyColumns: DataTableColumn<FuelPredictionResult>[] = [
    { key: 'createdAt', label: 'Timestamp', sortable: true, sortValue: (r) => r.createdAt, render: (r) => <span className="tabular-nums">{r.createdAt}</span> },
    { key: 'vesselName', label: 'Vessel', sortable: true, sortValue: (r) => r.vesselName, render: (r) => r.vesselName },
    { key: 'scope', label: 'Scope', render: (r) => r.scope === 'voyage' ? 'Total Voyage' : 'Route Segment' },
    { key: 'modelUsed', label: 'Model', render: (r) => r.qpsoTuned ? `${r.modelUsed} + QPSO` : r.modelUsed },
    { key: 'predictedFuelKg', label: 'Predicted Fuel (kg)', align: 'right', sortable: true, sortValue: (r) => r.predictedFuelKg, render: (r) => `${r.predictedFuelKg.toLocaleString()} kg` },
    { key: 'predictedRateKgPerHour', label: 'Rate (kg/h)', align: 'right', sortable: true, sortValue: (r) => r.predictedRateKgPerHour, render: (r) => `${r.predictedRateKgPerHour.toFixed(1)} kg/h` },
  ];
  const readinessCandidate = readinessResult?.ok ? readinessResult.data : null;
  const readiness = readinessCandidate && !Array.isArray(readinessCandidate) && typeof readinessCandidate.summary === 'string'
    ? readinessCandidate
    : null;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Fuel Consumption Prediction"
        description="Operational predictions require time-aligned, unit-verified measurements for the trained model's complete feature schema."
        actions={<button type="button" onClick={() => void loadDependencies()} className={UI_BUTTON_OUTLINE}><RefreshCw className="w-4 h-4" aria-hidden="true" />Refresh</button>}
      />

      <section className={`${UI_CARD} p-5 space-y-4`}>
        <div>
          <h2 className="text-xl font-semibold text-[var(--text-primary)]">Operational readiness</h2>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            {readiness?.summary || readinessResult?.error || 'Checking model and input readiness…'}
          </p>
        </div>
        {readiness ? <>
          <div className="flex flex-wrap gap-3 text-sm">
            <span className="rounded border border-[var(--border-color)] px-3 py-2">XGBoost artifact: {readiness.models.XGBoost?.artifact || 'unknown'}; operational use: unavailable</span>
            <span className="rounded border border-[var(--border-color)] px-3 py-2">MLP: {readiness.models.MLP?.artifact || 'unavailable'}</span>
            <span className="rounded border border-[var(--border-color)] px-3 py-2">Registered vessels: {vessels.length}</span>
            <span className="rounded border border-[var(--border-color)] px-3 py-2">Registered voyages: {voyages.length}</span>
          </div>
          <ul className="list-disc space-y-1 pl-5 text-sm text-[var(--text-secondary)]">
            {readiness.blockers.map((blocker) => <li key={blocker}>{blocker}</li>)}
          </ul>
          <details>
            <summary className="cursor-pointer text-sm font-semibold text-[var(--text-primary)]">Inspect {readiness.features.length} required model features</summary>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead><tr className="border-b border-[var(--border-color)] text-[var(--text-secondary)]"><th className="py-2 pr-3">Feature</th><th className="py-2 pr-3">Source status</th><th className="py-2">Finding</th></tr></thead>
                <tbody>{readiness.features.map((feature) => <tr key={feature.name} className="border-b border-[var(--border-color)]"><td className="py-2 pr-3 font-mono text-xs">{feature.name}{feature.critical ? ' *' : ''}</td><td className="py-2 pr-3">{feature.status}</td><td className="py-2 text-[var(--text-secondary)]">{feature.detail}</td></tr>)}</tbody>
              </table>
            </div>
          </details>
          <button type="button" disabled className="cursor-not-allowed rounded bg-gray-400 px-4 py-2 text-sm font-semibold text-white" title="Prediction is disabled until readiness checks pass">Prediction unavailable until readiness checks pass</button>
        </> : <StateView compact state={readinessResult ? (readinessResult.ok ? 'empty' : 'error') : 'loading'} emptyTitle="Readiness unavailable" emptyDescription={readinessResult?.error || (readinessResult?.ok ? 'The backend returned an invalid readiness response.' : 'Loading audited feature and model status.')} errorMessage={readinessResult?.error} onRetry={() => void loadDependencies()} onConfigureBackend={() => navigate('settings')} />}
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold text-[var(--text-primary)]">Prediction History</h2>
        <DataTable rows={rows} columns={historyColumns} getRowKey={(r) => r.id} state={historyState} pageSizeDefault={preferences.defaultPageSize} searchPlaceholder="Search prediction history..." searchFilter={(r, q) => r.vesselName.toLowerCase().includes(q) || r.modelUsed.toLowerCase().includes(q)} emptyTitle="No fuel predictions available" emptyDescription="No operational prediction records are currently available." errorMessage={historyResult?.error} onRetry={() => void loadDependencies()} onConfigureBackend={() => navigate('settings')} />
      </section>
    </div>
  );
};
