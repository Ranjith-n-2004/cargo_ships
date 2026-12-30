import { useApp } from '../context/AppContext';
import { recommend } from '../modules/FleetTradeoffs';

export function useScenario() {
  const { fleetSnapshot, fleetPriority, inspectedPlan, setInspectedPlan, voyageEstimate: ml,
    accountingSource, setAccountingSource, navigate } = useApp();
  const plans = fleetSnapshot?.plans ?? [];
  const recommended = recommend(plans, fleetPriority);
  const selected = plans[inspectedPlan ?? -1] ?? recommended;
  const useModel = Boolean(ml && (!selected || accountingSource === 'voyage'));
  const totals = useModel ? ml : selected;
  const rows = useModel && ml ? ml.segments.map(s => ({
    ...s, label: ml.voyage + ' / Segment ' + s.segmentOrder, name: ml.vessel,
    fuelType: ml.fuelType, price: ml.price, factor: ml.factor,
  })) : (selected?.assignments ?? []).map(a => ({ ...a, label: a.voyage + ' / ' + a.vessel }));

  return { plans, selected, recommended, useModel, totals, rows, ml, fleetPriority, inspectedPlan,
    setInspectedPlan, accountingSource, setAccountingSource, navigate };
}
