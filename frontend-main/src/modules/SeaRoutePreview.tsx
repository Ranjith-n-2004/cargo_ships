import React, { useEffect, useMemo, useRef, useState } from 'react';
import L from 'leaflet';
import { ArrowLeftRight } from 'lucide-react';
import { apiClient } from '../services/apiClient';
import { fleetApi } from '../services/fleetApi';
import { useApp } from '../context/AppContext';
import { inputBaseClass } from '../components/ui/FormField';
import { UI_CARD, UI_BUTTON_OUTLINE } from '../theme/tokens';
import type { Voyage } from '../types/fleet';

type Point = [number, number];
type Port = { id: string; name: string; country: string; point: Point };
type Track = { points: Point[]; distanceNm: number; gapsNm: number[] };
const aliases: Record<string, string[]> = {
  '49030': ['Mangalore', 'Mangaluru', 'New Mangaluru', 'Manglore', 'New Manglore'],
  '7640': ['New York', 'NYC', 'Port of New York'],
  '49480': ['Visakhapatnam', 'Vizag', 'Vishakapatnam'],
};
const normalize = (s: string) => s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]/g, '');
const label = (p: Port) => p.name + ' (' + p.country + ') #' + p.id;

function indexPorts(ports: Port[]) {
  const exact = new Map<string, Port | null>();
  const entries = ports.map(port => {
    const terms = [label(port), port.name, ...port.name.split(/[()]/), ...(aliases[port.id] || [])]
      .map(normalize).filter(Boolean);
    for (const key of terms) {
      exact.set(key, exact.has(key) && exact.get(key) !== port ? null : port);
    }
    return { port, terms };
  });
  return { exact, entries };
}

function SeaMap({ from, to, track }: { from: Port; to: Port; track: Track }) {
  const ref = useRef<HTMLDivElement>(null);
  const [offline, setOffline] = useState(false);
  useEffect(() => {
    if (!ref.current) return;
    const map = L.map(ref.current, { scrollWheelZoom: false });
    const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
      maxZoom: 19,
    });
    tiles.on('tileerror', () => setOffline(true)).addTo(map);
    const line = L.polyline(track.points, { color: '#095985', weight: 4 }).addTo(map);
    [from, to].forEach((port, i) => {
      const end = track.points[i ? track.points.length - 1 : 0];
      const [lat, lon] = port.point;
      const point: Point = [lat, lon + 360 * Math.round((end[1] - lon) / 360)];
      L.polyline([point, end], { color: '#a95307', dashArray: '4 5' }).addTo(map);
      const text = document.createElement('span');
      text.textContent = port.name;
      L.circleMarker(point, { radius: 6, color: 'white', weight: 2, fillColor: i ? '#102A43' : '#08754F', fillOpacity: 1 })
        .bindTooltip(text, { permanent: true, direction: point[1] < line.getBounds().getCenter().lng ? 'right' : 'left' })
        .addTo(map);
      line.getBounds().extend(point);
    });
    const fit = () => map.fitBounds(line.getBounds(), { padding: [24, 42], maxZoom: 12, animate: false });
    fit();
    const observer = new ResizeObserver(() => { map.invalidateSize(); fit(); });
    observer.observe(ref.current);
    return () => { observer.disconnect(); map.remove(); };
  }, [from, to, track]);
  return <>
    <div ref={ref} className="relative isolate h-[390px] rounded-lg" aria-label="Estimated sea route" />
    {offline && <p>Some map tiles could not load. Check your internet connection.</p>}
  </>;
}

export function SeaRoutePreview() {
  const { navigationIntent } = useApp();
  const initial = navigationIntent?.routeVoyage;
  const [ports, setPorts] = useState<Port[]>([]);
  const [voyages, setVoyages] = useState<Voyage[]>([]);
  const [catalogError, setCatalogError] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [voyage, setVoyage] = useState<Voyage | undefined>(initial);
  const [origin, setOrigin] = useState(initial?.originPort || '');
  const [destination, setDestination] = useState(initial?.destinationPort || '');
  const [speed, setSpeed] = useState(String(initial?.segments.length === 1 ? initial.segments[0].plannedSpeedKnots : 14));
  const [result, setResult] = useState<{ key: string; data: Track | null; error: string | null }>();
  const index = useMemo(() => indexPorts(ports), [ports]);
  const from = index.exact.get(normalize(origin));
  const to = index.exact.get(normalize(destination));
  const key = from && to && from !== to ? from.id + '/' + to.id : '';
  const current = result?.key === key ? result : undefined;
  const nm = current?.data?.distanceNm;
  const hours = nm && Number(speed) > 0 ? nm / Number(speed) : null;
  useEffect(() => {
    let active = true;
    setCatalogError('');
    void apiClient.request<Port[]>('/routes/ports/').then(r => {
      if (!active) return;
      if (r.ok && Array.isArray(r.data) && r.data.length) setPorts(r.data);
      else setCatalogError(r.error || 'No ports available.');
    });
    void fleetApi.listVoyages().then(r => {
      if (active && r.ok && Array.isArray(r.data)) setVoyages(r.data);
    });
    return () => { active = false; };
  }, [attempt]);
  useEffect(() => {
    if (!key || !from || !to) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      const r = await apiClient.request<Track>('/routes/preview/?origin=' + from.id + '&destination=' + to.id,
        { signal: controller.signal, timeoutMs: 30000 });
      if (!controller.signal.aborted) setResult({ key, data: r.data, error: r.error });
    }, 250);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [key, from, to, attempt]);

  function choose(v?: Voyage) {
    setVoyage(v);
    setOrigin(v?.originPort || '');
    setDestination(v?.destinationPort || '');
    setSpeed(String(v?.segments.length === 1 ? v.segments[0].plannedSpeedKnots : 14));
  }
  function field(title: string, value: string, change: (v: string) => void) {
    const query = normalize(value);
    const match = index.exact.get(query);
    const options = query ? index.entries.filter(e => e.terms.some(t => t.includes(query))).slice(0, 20) : [];
    return <label className="min-w-0 flex-1 font-semibold">{title} port
      <input className={inputBaseClass} list={title + '-ports'} value={value} autoComplete="off"
        placeholder={title === 'Origin' ? 'Mangalore' : 'New York'}
        onChange={e => { setVoyage(undefined); change(e.target.value); }} />
      <datalist id={title + '-ports'}>{options.map(({ port }) => <option key={port.id} value={label(port)} />)}</datalist>
      {ports.length > 0 && value && <span className="block text-xs font-normal mt-1">{match ? match.name + ', ' + match.country :
        options.length ? 'Select a matching port from the list.' : 'No match. Try a different spelling.'}</span>}
    </label>;
  }
  return <section className={UI_CARD + ' space-y-4 p-5 text-sm'}>
    <div className="flex flex-wrap items-center justify-between gap-3">
      <h2 className="text-xl font-semibold">Sea route preview</h2>
      <button type="button" className={UI_BUTTON_OUTLINE} onClick={() => {
        setVoyage(undefined); setOrigin('Mangalore'); setDestination('New York'); setSpeed('14');
      }}>Try Mangalore to New York</button>
    </div>
    {voyages.length > 0 && <label className="block">Saved voyage
      <select className={inputBaseClass} value={voyage?.id || ''} onChange={e => choose(voyages.find(v => v.id === e.target.value))}>
        <option value="">Choose ports manually</option>
        {voyages.map(v => <option key={v.id} value={v.id}>{v.voyageId} / {v.originPort} to {v.destinationPort}</option>)}
      </select>
    </label>}
    <div className="flex flex-col gap-3 sm:flex-row sm:items-start">
      {field('Origin', origin, setOrigin)}
      <button type="button" className={UI_BUTTON_OUTLINE + ' sm:mt-5 self-start'} aria-label="Swap ports"
        onClick={() => { setVoyage(undefined); setOrigin(destination); setDestination(origin); }}><ArrowLeftRight size={17} /></button>
      {field('Destination', destination, setDestination)}
      <label className="sm:w-32">Speed (knots)<input type="number" min="0.01" step="any" className={inputBaseClass}
        value={speed} onChange={e => setSpeed(e.target.value)} /></label>
    </div>
    {catalogError ? <p role="alert">{catalogError} <button className="underline" onClick={() => setAttempt(a => a + 1)}>Retry</button></p>
      : !ports.length ? <p>Loading ports...</p> : <p>Search {ports.length.toLocaleString()} ports from the NGA World Port Index. The map updates automatically.</p>}
    {voyage && <p>Saved distance: {voyage.totalDistanceNm ?? 'Unknown'} nm. This preview uses the two ports only and leaves your voyage unchanged.</p>}
    {from && from === to && <p role="alert">Choose two different ports.</p>}
    {key && !current && <p role="status">Finding a sea route...</p>}
    {current?.error && <p role="alert">{current.error} <button className="underline" onClick={() => { setResult(undefined); setAttempt(a => a + 1); }}>Retry</button></p>}
    {from && to && current?.data && <div className="space-y-3">
      <div className="rounded-lg bg-[var(--bg-elevated)] p-4 flex flex-wrap justify-between gap-3 font-semibold" aria-live="polite">
        <span>{from.name} &rarr; {to.name}</span>
        <span>{nm?.toFixed(2)} nm offshore</span>
        <span>{hours && Number.isFinite(hours) ? hours.toFixed(2) + ' h / ' + (hours / 24).toFixed(2) + ' days' : 'Enter a positive speed'}</span>
      </div>
      <SeaMap key={key} from={from} to={to} track={current.data} />
      <p>Blue shows an estimated sea path. Dashed port connections ({current.data.gapsNm.map(g => g.toFixed(1)).join(' and ')} nm) are unverified and excluded from distance and time.</p>
    </div>}
    <p className="text-[var(--text-secondary)]">For comparison only. Routes have not been validated for navigation. Estimates omit port access, weather, vessel restrictions and canal delays.</p>
  </section>;
}
