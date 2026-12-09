import React, { useCallback, useEffect, useState } from 'react';
import { Compass, RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { StateView } from '../components/ui/StateView';
import { useApp } from '../context/AppContext';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { ResearchRouteSummary } from '../types/fleet';

export const RoutePlanningPage: React.FC = () => {
  const { navigate } = useApp();
  const [loading, setLoading] = useState(true);
  const [result, setResult] = useState<ApiResult<ResearchRouteSummary> | null>(null);

  const loadSummary = useCallback(async () => {
    setLoading(true);
    setResult(await fleetApi.getResearchRouteSummary());
    setLoading(false);
  }, []);
  useEffect(() => { void loadSummary(); }, [loadSummary]);

  const data = result?.ok && result.data && !Array.isArray(result.data) && result.data.routeId ? result.data : null;

  return <div className="space-y-6">
    <PageHeader title="Maritime Route Planning" description="Operational route generation is disabled until navigable route geometry, port access, bathymetry and navigation constraints are validated." actions={<button type="button" onClick={() => void loadSummary()} className={UI_BUTTON_OUTLINE}><RefreshCw className="h-4 w-4" aria-hidden="true" />Refresh research summary</button>} />

    <section className={`${UI_CARD} space-y-3 p-5`}>
      <div className="flex items-center gap-2"><Compass className="h-5 w-5 text-[var(--text-secondary)]" aria-hidden="true" /><h2 className="text-xl font-semibold">Operational planning unavailable</h2></div>
      <p className="text-sm text-[var(--text-secondary)]">The route planner will not return a route until the system can validate the complete port-to-port path, including port access and navigational constraints.</p>
      <button type="button" disabled className="cursor-not-allowed rounded bg-gray-400 px-4 py-2 text-sm font-semibold text-white">Operational route planning unavailable</button>
    </section>

    <section className={`${UI_CARD} space-y-4 p-5`}>
      <div>
        <span className="inline-flex rounded border border-amber-500 px-2 py-1 text-xs font-bold text-amber-700">RESEARCH · NOT NAVIGATION READY</span>
        <h2 className="mt-2 text-xl font-semibold">Saved AIS route evaluation</h2>
      </div>
      {data ? <>
        <div className="grid grid-cols-2 gap-4 text-sm md:grid-cols-4">
          <div><span className="text-[var(--text-secondary)]">Candidate</span><p className="font-semibold">{data.routeId}</p></div>
          <div><span className="text-[var(--text-secondary)]">Ports</span><p className="font-semibold">{data.origin} → {data.destination}</p></div>
          <div><span className="text-[var(--text-secondary)]">AIS evidence</span><p className="font-semibold">{data.aisEvidenceClass}; {data.aisTransitionCount} transitions / {data.uniqueVessels} vessels</p></div>
          <div><span className="text-[var(--text-secondary)]">Graph path</span><p className="font-semibold">{data.graphPathStatus}; {data.graphPathNodeCount} nodes; {data.selectedGraphPathDistanceNm?.toFixed(1) ?? 'Not established'} nm</p></div>
          <div><span className="text-[var(--text-secondary)]">Origin access</span><p className="font-semibold">{data.originPortAccessStatus}</p></div>
          <div><span className="text-[var(--text-secondary)]">Destination access</span><p className="font-semibold">{data.destinationPortAccessStatus}</p></div>
          <div><span className="text-[var(--text-secondary)]">Port-to-port navigable distance</span><p className="font-semibold">{data.navigablePortToPortDistanceNm === null ? 'Not established' : `${data.navigablePortToPortDistanceNm.toFixed(1)} nm`}</p></div>
          <div><span className="text-[var(--text-secondary)]">Optimization eligibility</span><p className="font-semibold">{data.optimizationEligibility}</p></div>
        </div>
        <p className="rounded bg-[var(--bg-elevated)] p-3 text-sm">{data.limitation}</p>
        <p className="text-xs text-[var(--text-secondary)]">Evaluated {data.evaluatedAt}. Candidate status: {data.selectionStatus}. This saved result is for research review only and is not a route recommendation.</p>
      </> : <StateView compact state={loading ? 'loading' : result && !result.ok ? 'error' : 'empty'} emptyTitle="No route alternatives loaded" emptyDescription={result?.error || 'The saved provisional route research summary is unavailable.'} errorMessage={result?.error} onRetry={() => void loadSummary()} onConfigureBackend={() => navigate('settings')} />}
    </section>
  </div>;
};
