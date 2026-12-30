import React, { useCallback, useEffect, useState } from 'react';
import { FleetScenario } from './FleetScenario';
import { RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { DataTable, DataTableColumn } from '../components/ui/DataTable';
import { useApp } from '../context/AppContext';
import { resolveDataState } from '../hooks/useApiData';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE } from '../theme/tokens';
import { OptimizationRun } from '../types/fleet';

export const OptimizationPage: React.FC = () => {
  const { preferences } = useApp();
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
    <PageHeader title="Fleet Optimization" description="Select planned voyages to compare vessel assignments by fuel, emissions, cost and travel time." actions={<button type="button" onClick={() => void loadRuns()} className={UI_BUTTON_OUTLINE}><RefreshCw className="h-4 w-4" aria-hidden="true" />Refresh</button>} />

    {!loading && <FleetScenario />}

    {(runs.length > 0 || result?.ok === false) && <section className="space-y-3">
      <h2 className="text-xl font-semibold">Previous assignments</h2>
      <DataTable rows={runs} columns={columns} getRowKey={(run) => run.id} state={resolveDataState(loading, result)} pageSizeDefault={preferences.defaultPageSize} searchPlaceholder="Search operational runs..." searchFilter={(run, query) => run.id.toLowerCase().includes(query) || run.voyageId.toLowerCase().includes(query) || run.algorithm.toLowerCase().includes(query)} emptyTitle="No optimization results available" emptyDescription="No live operational optimization runs are available." errorMessage={result?.error} onRetry={() => void loadRuns()} />
    </section>}
  </div>;
};
