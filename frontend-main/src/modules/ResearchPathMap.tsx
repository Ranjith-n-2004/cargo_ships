import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import { fleetApi } from '../services/fleetApi';
import { UI_CARD } from '../theme/tokens';
import { inputBaseClass } from '../components/ui/FormField';
import type { ResearchRouteSummary, Voyage } from '../types/fleet';

export function ResearchPathMap({ data, signedIn }: { data: ResearchRouteSummary; signedIn: boolean }) {
  const [number, setNumber] = useState(data.selectedPath);
  const [voyages, setVoyages] = useState<Voyage[]>([]);
  const [error, setError] = useState('');
  const [id, setId] = useState('');
  const container = useRef<HTMLDivElement>(null);
  const path = data.paths?.find(p => p.number === number);

  useEffect(() => {
    if (!signedIn) return;
    let active = true;
    void fleetApi.listVoyages().then(res => {
      if (!active) return;
      if (!res.ok || !Array.isArray(res.data)) {
        setError(res.error || 'Unable to load saved voyages.');
        return;
      }
      const same = (a: string, b: string) => a.trim().toLowerCase() === b.trim().toLowerCase();
      const matches = res.data.filter(v => same(v.originPort, data.origin) && same(v.destinationPort, data.destination));
      setVoyages(matches);
      setId(matches[0]?.id || '');
    });
    return () => { active = false; };
  }, [signedIn, data]);

  useEffect(() => {
    if (!container.current || !path || !data.originPoint || !data.destinationPoint) return;
    const map = L.map(container.current, { scrollWheelZoom: false });
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
    }).addTo(map);
    const color = path.landSamples ? '#b91c1c' : '#036b83';
    L.polyline(path.points, { color, weight: 4 }).addTo(map);
    path.points.forEach((point, i) => {
      L.circleMarker(point, { radius: 4, color, fillOpacity: 1 }).bindTooltip('Point ' + (i + 1)).addTo(map);
    });
    function port(point: [number, number], end: [number, number], name: string, direction: 'left' | 'right') {
      L.polyline([point, end], { color: '#dc2626', dashArray: '5 5' }).addTo(map);
      const label = document.createElement('span');
      label.textContent = name;
      L.circleMarker(point, { color: '#102a43', radius: 5, fillOpacity: 1 })
        .bindTooltip(label, { permanent: true, direction }).addTo(map);
    }
    port(data.originPoint, path.points[0], data.origin, 'right');
    port(data.destinationPoint, path.points[path.points.length - 1], data.destination, 'left');
    map.fitBounds([data.originPoint, ...path.points, data.destinationPoint], { padding: [25, 35] });
    return () => { map.remove(); };
  }, [data, path]);

  if (!path) return null;
  const voyage = voyages.find(v => v.id === id);
  const speed = voyage?.segments.length === 1 ? voyage.segments[0].plannedSpeedKnots : null;
  return <section className={UI_CARD + ' space-y-3 p-5 text-sm text-[var(--text-primary)]'}>
    <h2 className="text-xl font-semibold">{data.origin} to {data.destination}</h2>
    <p className="font-semibold">Research map only. Dashed red lines mark port approaches that intersect land.</p>
    <label className="block">Offshore path
      <select className={inputBaseClass} value={number} onChange={e => setNumber(Number(e.target.value))}>
        {data.paths?.map(p => <option key={p.number} value={p.number}>Alternative {p.number} / {p.distanceNm.toFixed(2)} nm / {p.landSamples ? 'Land detected' : 'No land detected in samples'}</option>)}
      </select>
    </label>
    <div ref={container} className="relative isolate h-[340px] rounded-lg" aria-label="Provisional offshore path map" />
    <p>{path.points.length - 1} offshore legs / {path.distanceNm.toFixed(2)} nm / {path.landSamples} land samples. Port approaches excluded.</p>
    {signedIn && (voyage ? <>
      <label className="block">Compare saved voyage
        <select className={inputBaseClass} value={id} onChange={e => setId(e.target.value)}>
          {voyages.map(v => <option key={v.id} value={v.id}>{v.voyageId} / {v.vesselName || 'Unassigned'}</option>)}
        </select>
      </label>
      <p>Saved plan {Number(voyage.totalDistanceNm || 0).toFixed(2)} nm / {Number(voyage.estimatedDurationHours || 0).toFixed(2)} h.
        {speed && speed > 0 && !path.landSamples ? ' Offshore scenario at ' + speed + ' kn takes ' + (path.distanceNm / speed).toFixed(2) + ' h.' : ''}</p>
      <p>This comparison leaves your saved voyage and fuel inputs unchanged.</p>
    </> : <p>{error || 'No matching voyage loaded for these ports.'}</p>)}
  </section>;
}
