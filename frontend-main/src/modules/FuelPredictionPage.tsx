import { VoyageFuel } from './VoyageFuel';
import { ManualFuel } from "./ManualFuel";
import { FuelEvaluation, VoyageEstimate } from './FuelExperiments';
import React, { useCallback, useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { DataTable, DataTableColumn } from '../components/ui/DataTable';
import { useApp } from '../context/AppContext';
import { resolveDataState } from '../hooks/useApiData';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE } from '../theme/tokens';
import { FuelPredictionResult, Vessel, Voyage } from '../types/fleet';

export const FuelPredictionPage: React.FC = () => {
  const { navigate, preferences } = useApp();
  const [vessels, setVessels] = useState<Vessel[]>([]);
  const [voyages, setVoyages] = useState<Voyage[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyResult, setHistoryResult] = useState<ApiResult<FuelPredictionResult[]> | null>(null);
  const loadDependencies = useCallback(async () => {
    setHistoryLoading(true);
    const [vesselsRes, voyagesRes, historyRes] = await Promise.all([
      fleetApi.listVessels(),
      fleetApi.listVoyages(),
      fleetApi.listFuelPredictions(),
    ]);
    setVessels(vesselsRes.ok && Array.isArray(vesselsRes.data) ? vesselsRes.data : []);
    setVoyages(voyagesRes.ok && Array.isArray(voyagesRes.data) ? voyagesRes.data : []);
    setHistoryResult(historyRes);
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
  return (
    <div className="space-y-6">
      <PageHeader
        title="Fuel Consumption Prediction"
        description="Estimate fuel for a saved voyage, try a single model prediction or evaluate the model on test data."
        actions={<button type="button" onClick={() => void loadDependencies()} className={UI_BUTTON_OUTLINE}><RefreshCw className="w-4 h-4" aria-hidden="true" />Refresh</button>}
      />

      <VoyageFuel voyages={voyages} />
      <ManualFuel />
      <FuelEvaluation />
      <VoyageEstimate voyages={voyages} vessels={vessels} />

      {(rows.length > 0 || historyResult?.ok === false) && <section className="space-y-3">
        <h2 className="text-xl font-semibold text-[var(--text-primary)]">Prediction History</h2>
        <DataTable rows={rows} columns={historyColumns} getRowKey={(r) => r.id} state={historyState} pageSizeDefault={preferences.defaultPageSize} searchPlaceholder="Search prediction history..." searchFilter={(r, q) => r.vesselName.toLowerCase().includes(q) || r.modelUsed.toLowerCase().includes(q)} emptyTitle="No fuel predictions available" emptyDescription="No operational prediction records are currently available." errorMessage={historyResult?.error} onRetry={() => void loadDependencies()} />
      </section>}
    </div>
  );
};
