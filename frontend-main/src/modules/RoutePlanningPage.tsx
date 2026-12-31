import React, { useCallback, useEffect, useState } from 'react';
import { SeaRoutePreview } from './SeaRoutePreview';
import { ResearchPathMap } from './ResearchPathMap';
import { RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout/PageHeader';
import { StateView } from '../components/ui/StateView';
import { useApp } from '../context/AppContext';
import { ApiResult } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { UI_BUTTON_OUTLINE, UI_CARD } from '../theme/tokens';
import { ResearchRouteSummary } from '../types/fleet';

export const RoutePlanningPage: React.FC = () => {
  const { user } = useApp();
  const [study, setStudy] = useState(false);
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
    <PageHeader title="Maritime Route Planning" description="Choose two ports or open a saved voyage to estimate sailing distance and time." />
    <SeaRoutePreview />
    <details onToggle={e => setStudy(e.currentTarget.open)} className="space-y-4">
      <summary className="cursor-pointer font-semibold">Research example / Port Everglades to Nassau</summary>
      <button type="button" onClick={() => void loadSummary()} className={UI_BUTTON_OUTLINE}><RefreshCw className="h-4 w-4" aria-hidden="true" />Refresh example</button>
        {study && data?.paths?.length ? <ResearchPathMap data={data} signedIn={Boolean(user)} /> : null}

    <section className={`${UI_CARD} space-y-4 p-5`}>
      <div>
        <span className="inline-flex rounded border border-amber-500 px-2 py-1 text-xs font-bold text-amber-700">RESEARCH · NOT NAVIGATION READY</span>
        <h2 className="mt-2 text-xl font-semibold">Saved AIS route evaluation</h2>
      </div>
      {data ? <>
        <div className="grid grid-cols-2 gap-4 text-sm md:grid-cols-4">
          <div><span className="text-[var(--text-secondary)]">Ports</span><p className="font-semibold">{data.origin} → {data.destination}</p></div>
          <div><span className="text-[var(--text-secondary)]">Vessels observed</span><p className="font-semibold">{data.uniqueVessels}</p></div>
          <div><span className="text-[var(--text-secondary)]">Offshore distance</span><p className="font-semibold">{data.selectedGraphPathDistanceNm?.toFixed(1) ?? 'Unknown'} nm</p></div>
          <div><span className="text-[var(--text-secondary)]">Port-to-port navigable distance</span><p className="font-semibold">{data.navigablePortToPortDistanceNm === null ? 'Not established' : `${data.navigablePortToPortDistanceNm.toFixed(1)} nm`}</p></div>
        </div>
        <p className="rounded bg-[var(--bg-elevated)] p-3 text-sm">{data.limitation}</p>
      </> : <StateView compact state={loading ? 'loading' : result && !result.ok ? 'error' : 'empty'} emptyTitle="No route alternatives loaded" emptyDescription={result?.error || 'The saved provisional route research summary is unavailable.'} errorMessage={result?.error} onRetry={() => void loadSummary()} />}
    </section>
    </details>
  </div>;
};
