import React, { useCallback, useEffect, useState } from 'react';
import { FlaskConical, RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { DataTable, DataTableColumn } from '../components/ui/DataTable';
import { useApp } from '../context/AppContext';
import { resolveDataState } from '../hooks/useApiData';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE, UI_BUTTON_PRIMARY, UI_CARD } from '../theme/tokens';
import { OptimizationRun } from '../types/fleet';

export const OptimizationPage: React.FC = () => {
  const { navigate, preferences } = useApp();
  const [loading, setLoading] = useState(true);
  const [result, setResult] = useState<ApiResult<OptimizationRun[]> | null>(null);

  const loadRuns = useCallback(async () => {
    setLoading(true);
    setResult(await fleetApi.listOptimizationRuns());
    setLoading(false);
  }, []);
  useEffect(() => { void loadRuns(); }, [loadRuns]);

  const runs = result?.ok && Array.isArray(result.data) ? result.data : [];
  const columns: DataTableColumn<OptimizationRun>[] = [
    { key: 'id', label: 'Run ID', render: (run) => <span className="font-medium tabular-nums">{run.id}</span> },
    { key: 'algorithm', label: 'Algorithm', sortable: true, sortValue: (run) => run.algorithm, render: (run) => run.algorithm },
    { key: 'voyageId', label: 'Voyage', render: (run) => run.voyageId },
    { key: 'status', label: 'Status', sortable: true, sortValue: (run) => run.status, render: (run) => `${run.status} (${run.progressPercent}%)` },
    { key: 'bestFuelKg', label: 'Fuel (kg)', align: 'right', render: (run) => run.bestFuelKg === null ? '—' : run.bestFuelKg.toLocaleString() },
    { key: 'bestCo2Kg', label: 'CO2 (kg)', align: 'right', render: (run) => run.bestCo2Kg === null ? '—' : run.bestCo2Kg.toLocaleString() },
    { key: 'bestCost', label: 'Cost', align: 'right', render: (run) => run.bestCost === null ? '—' : `${run.currency} ${run.bestCost.toLocaleString()}` },
    { key: 'bestDurationHours', label: 'Duration (h)', align: 'right', render: (run) => run.bestDurationHours === null ? '—' : run.bestDurationHours.toFixed(1) },
  ];

  return <div className="space-y-6">
    <PageHeader title="Live Fleet Optimization" description="Operational optimization uses only verified live fuel, emissions, price, route and feasibility inputs." actions={<button type="button" onClick={() => void loadRuns()} className={UI_BUTTON_OUTLINE}><RefreshCw className="h-4 w-4" aria-hidden="true" />Refresh</button>} />

    <section className={`${UI_CARD} space-y-3 p-5`}>
      <h2 className="text-xl font-semibold">Live execution is unavailable</h2>
      <p className="text-sm text-[var(--text-secondary)]">The current system has no validated operational fuel and route inputs for the four optimization objectives. No live optimization run has been submitted or inferred from simulated results.</p>
      <button type="button" onClick={() => navigate('research-demo')} className={UI_BUTTON_PRIMARY}><FlaskConical className="h-4 w-4" aria-hidden="true" />Open separate simulated research demo</button>
    </section>

    <section className="space-y-3">
      <h2 className="text-xl font-semibold">Live Optimization Run History</h2>
      <DataTable rows={runs} columns={columns} getRowKey={(run) => run.id} state={resolveDataState(loading, result)} pageSizeDefault={preferences.defaultPageSize} searchPlaceholder="Search operational runs..." searchFilter={(run, query) => run.id.toLowerCase().includes(query) || run.voyageId.toLowerCase().includes(query) || run.algorithm.toLowerCase().includes(query)} emptyTitle="No optimization results available" emptyDescription="No live operational optimization runs are available." errorMessage={result?.error} onRetry={() => void loadRuns()} onConfigureBackend={() => navigate('settings')} />
    </section>
  </div>;
};
