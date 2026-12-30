import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ScenarioDashboard } from './ScenarioDashboard';
import { Navigation, Package, RefreshCw, Ship } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { BackendChart } from '../components/ui/BackendChart';
import { StateView } from '../components/ui/StateView';
import { useApp } from '../context/AppContext';
import { resolveDataState } from '../hooks/useApiData';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import {
  THEME_COLORS,
  UI_BUTTON_OUTLINE,
  UI_BUTTON_PRIMARY,
  UI_BUTTON_SECONDARY,
  UI_CARD,
} from '../theme/tokens';
import { DashboardSummary, DataState } from '../types/fleet';

export const DashboardPage: React.FC = () => {
  const { navigate } = useApp();
  const [loading, setLoading] = useState(true);
  const [result, setResult] = useState<ApiResult<DashboardSummary> | null>(null);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    const res = await fleetApi.getDashboardSummary();
    setResult(res);
    setLoading(false);
  }, []);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const dataState: DataState = resolveDataState(loading, result);
  const summary = dataState === 'success' ? result?.data ?? null : null;

  const formatMetric = (val: number | undefined | null, unit?: string): string => {
    if (summary === null || val === undefined || val === null) return '—';
    return unit ? `${val.toLocaleString()} ${unit}` : val.toLocaleString();
  };

  const fuelChartConfig = useMemo(() => {
    if (!summary || summary.fuelAnalytics.length === 0) return null;
    return {
      type: 'bar' as const,
      data: {
        labels: summary.fuelAnalytics.map((item) => item.label),
        datasets: [
          {
            label: 'Predicted Fuel (kg)',
            data: summary.fuelAnalytics.map((item) => item.valueKg),
            backgroundColor: THEME_COLORS.chart.fuelConsumption,
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
      },
    };
  }, [summary]);

  const emissionChartConfig = useMemo(() => {
    if (!summary || summary.emissionAnalytics.length === 0) return null;
    return {
      type: 'line' as const,
      data: {
        labels: summary.emissionAnalytics.map((item) => item.label),
        datasets: [
          {
            label: 'CO2 Emissions (kg)',
            data: summary.emissionAnalytics.map((item) => item.valueKg),
            borderColor: THEME_COLORS.chart.co2Emissions,
            backgroundColor: 'rgba(39, 174, 96, 0.14)',
            fill: true,
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
      },
    };
  }, [summary]);

  const performanceChartConfig = useMemo(() => {
    if (!summary || summary.voyagePerformance.length === 0) return null;
    return {
      type: 'bar' as const,
      data: {
        labels: summary.voyagePerformance.map((item) => item.label),
        datasets: [
          {
            label: 'Planned Duration (h)',
            data: summary.voyagePerformance.map((item) => item.plannedHours),
            backgroundColor: THEME_COLORS.chart.baseline,
          },
          {
            label: 'Actual Duration (h)',
            data: summary.voyagePerformance.map((item) => item.actualHours),
            backgroundColor: THEME_COLORS.chart.voyageDuration,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
      },
    };
  }, [summary]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Fleet dashboard"
        description="Review your latest estimates and check registered vessels, cargo and voyages."
        actions={
          <>
            <button type="button" onClick={() => void loadDashboard()} className={UI_BUTTON_OUTLINE}>
              <RefreshCw className="w-4 h-4" aria-hidden="true" />
              Refresh
            </button>
            <button
              type="button"
              onClick={() => navigate('vessels', { openCreateModal: true })}
              className={UI_BUTTON_PRIMARY}
            >
              <Ship className="w-4 h-4" aria-hidden="true" />
              Add Vessel
            </button>
            <button
              type="button"
              onClick={() => navigate('cargo', { openCreateModal: true })}
              className={UI_BUTTON_SECONDARY}
            >
              <Package className="w-4 h-4" aria-hidden="true" />
              Add Cargo
            </button>
            <button
              type="button"
              onClick={() => navigate('voyages', { openCreateModal: true })}
              className="inline-flex items-center justify-center gap-2 px-4 py-2 text-sm font-semibold rounded-md bg-[#086E69] hover:bg-[#075954] text-white transition-colors whitespace-nowrap shrink-0"
            >
              <Navigation className="w-4 h-4" aria-hidden="true" />
              Create Voyage
            </button>
          </>
        }
      />

      {dataState !== 'success' && (
        <StateView
          compact
          state={dataState}
          emptyTitle="Start building your fleet"
          emptyDescription="Start by adding a vessel, then register cargo and create a voyage."
          errorMessage={result?.error}
          onRetry={() => void loadDashboard()}

        />
      )}

      <ScenarioDashboard />

      <h2 className="text-xl font-semibold">Fleet overview</h2>
      <section aria-label="Key fleet metrics" className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          {
            label: 'Total Vessels',
            value: formatMetric(summary?.totalVessels),
            detail: summary ? 'All registered vessels' : 'No records yet',
          },
          {
            label: 'Active Voyages',
            value: formatMetric(summary?.activeVoyages),
            detail: summary ? 'Currently underway or scheduled' : 'No records yet',
          },
          {
            label: 'Registered Cargo',
            value: formatMetric(summary?.registeredCargo),
            detail: summary ? 'Cargo manifests' : 'No records yet',
          },
          {
            label: 'Predicted Fuel Consumption',
            value: summary?.hasFuelPredictions ? formatMetric(summary.predictedFuelConsumptionKg, 'kg') : '—',
            detail: summary?.hasFuelPredictions ? 'Recorded predictions' : 'No prediction records',
          },
          {
            label: 'CO2 Emissions',
            value: summary?.hasAccountingRecords ? formatMetric(summary.co2EmissionsKg, 'kg') : '—',
            detail: summary?.hasAccountingRecords ? 'Recorded fuel accounting' : 'No accounting records',
          },
          {
            label: 'Fuel Expenditure',
            value: summary?.hasAccountingRecords && summary.currency
              ? `${summary.currency} ${summary.fuelExpenditure.toLocaleString()}`
              : '—',
            detail: summary ? 'Recorded fuel costs' : 'Awaiting accounting service',
          },
          {
            label: 'Active Vessels',
            value:
              summary && summary.vesselAvailability.length > 0
                ? `${summary.vesselAvailability.filter(v => v.status === 'Active').reduce((acc, s) => acc + s.count, 0).toLocaleString()} units`
                : '—',
            detail:
              summary && summary.vesselAvailability.length > 0
                ? summary.vesselAvailability.map((v) => `${v.status}: ${v.count}`).join(' · ')
                : 'No availability status loaded',
          },
        ].filter(metric => metric.value !== '\u2014').map((metric) => (
          <div
            key={metric.label}
            className={`${UI_CARD} p-4 flex flex-col justify-between gap-2`}
          >
            <p className="text-[13px] font-medium text-[var(--text-secondary)]">
              {metric.label}
            </p>
            <p className="text-2xl font-bold text-[var(--text-primary)] tabular-nums">
              {metric.value}
            </p>
            <p className="text-[12px] text-[var(--text-secondary)]">{metric.detail}</p>
          </div>
        ))}
      </section>

      {summary && (summary.fuelAnalytics.length > 0 || summary.emissionAnalytics.length > 0) && <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <BackendChart
          title="Fuel Consumption Analytics"
          subtitle="Recorded predictions by UTC date (kg), latest 30 reporting days"
          state={dataState}
          hasData={Boolean(summary && summary.fuelAnalytics.length > 0)}
          config={fuelChartConfig}
          emptyTitle="No fuel consumption analytics available"
          emptyDescription="Fuel trends will appear here as predictions are recorded."
          errorMessage={result?.error}
          onRetry={() => void loadDashboard()}
        />

        <BackendChart
          title="Emission Analytics"
          subtitle="Recorded emissions by UTC date (kg), latest 30 reporting days"
          state={dataState}
          hasData={Boolean(summary && summary.emissionAnalytics.length > 0)}
          config={emissionChartConfig}
          emptyTitle="No emission analytics available"
          emptyDescription="CO2 emission charts will populate once voyage accounting data exists."
          errorMessage={result?.error}
          onRetry={() => void loadDashboard()}
        />
      </div>}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {summary && summary.voyagePerformance.length > 0 ? <BackendChart
          title="Voyage Performance"
          subtitle="Planned vs. actual voyage duration (hours)"
          state={dataState}
          hasData={Boolean(summary && summary.voyagePerformance.length > 0)}
          config={performanceChartConfig}
          emptyTitle="No voyage performance records available"
          emptyDescription="Voyage performance comparison will display once voyages are completed."
          errorMessage={result?.error}
          onRetry={() => void loadDashboard()}
        /> : <section className={UI_CARD + ' p-5 space-y-4'}>
          <h3 className="text-lg font-semibold">Fleet status</h3>
          {summary?.totalVessels ? summary.vesselAvailability.map(item => (
            <div key={item.status} className="text-sm">
              <div className="flex justify-between"><span>{item.status}</span><span>{item.count} / {summary.totalVessels}</span></div>
              <div className="mt-1 h-2 rounded-full bg-[var(--border-color)]">
                <div className="h-full rounded-full bg-teal-500" style={{ width: (100 * item.count / summary.totalVessels) + '%' }} />
              </div>
            </div>
          )) : <p className="text-sm">No vessel status data available.</p>}
        </section>}

        <section className={`${UI_CARD} p-5 flex flex-col gap-4`}>
          <div className="flex items-center justify-between gap-2">
            <div>
              <h3 className="text-lg font-semibold text-[var(--text-primary)]">
                Recent Voyages
              </h3>
              <p className="text-[13px] text-[var(--text-secondary)] mt-0.5">
                Five most recently created voyages
              </p>
            </div>
            <button
              type="button"
              onClick={() => navigate('voyages')}
              className="text-[13px] font-semibold text-[#176B87] dark:text-[#18A999] hover:underline whitespace-nowrap shrink-0"
            >
              View All
            </button>
          </div>

          {summary && summary.recentVoyages.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-[var(--border-color)] text-[12px] sm:text-[13px] text-[var(--text-secondary)]">
                    <th className="py-2 pr-3 font-semibold">Voyage ID</th>
                    <th className="py-2 pr-3 font-semibold">Route</th>
                    <th className="py-2 pr-3 font-semibold">Plan</th>
                    <th className="py-2 font-semibold">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border-color)] text-[13px] sm:text-sm">
                  {summary.recentVoyages.map((voyage) => (
                    <tr key={voyage.id} className="h-10">
                      <td className="py-2 pr-3 font-medium text-[var(--text-primary)]">
                        {voyage.voyageId}
                      </td>
                      <td className="py-2 pr-3 text-[var(--text-secondary)]">
                        {voyage.originPort} → {voyage.destinationPort}
                      </td>
                      <td className="py-2 pr-3">{voyage.segments?.length ? voyage.totalDistanceNm + ' nm / ' + voyage.estimatedDurationHours + ' h' : 'No segments'}</td>
                      <td className="py-2 text-[var(--text-primary)]">{voyage.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <StateView
              compact
              state={dataState === 'success' ? 'empty' : dataState}
              emptyTitle="No voyages created yet"
              emptyDescription="Create a voyage to assign vessels, cargo, and planned maritime routes."
              emptyActionLabel="Create Voyage"
              onEmptyAction={() => navigate('voyages', { openCreateModal: true })}
              errorMessage={result?.error}
              onRetry={() => void loadDashboard()}
            />
          )}
        </section>
      </div>
    </div>
  );
};
