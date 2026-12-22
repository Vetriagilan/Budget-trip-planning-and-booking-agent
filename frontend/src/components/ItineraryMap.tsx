import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import { ItineraryItem } from '../types';

const TYPE_COLORS: Record<string, string> = {
  FLIGHT: '#0284c7',
  TRAIN: '#0891b2',
  BUS: '#d97706',
  TAXI: '#06b6d4',
  HOTEL: '#4f46e5',
  RESTAURANT: '#059669',
  ACTIVITY: '#7c3aed',
};

interface ItineraryMapProps {
  items: ItineraryItem[];
  origin: string;
  destination: string;
}

export const ItineraryMap: React.FC<ItineraryMapProps> = ({ items, origin, destination }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [20.5937, 78.9629],
      zoom: 5,
      scrollWheelZoom: true,
    });

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 18,
    }).addTo(map);

    mapRef.current = map;
    layerRef.current = L.layerGroup().addTo(map);

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!map || !layer) return;

    layer.clearLayers();

    const mappedItems = (items || []).filter(
      (i) => typeof i.latitude === 'number' && typeof i.longitude === 'number'
    );
    if (mappedItems.length === 0) return;

    const routeCoords: [number, number][] = mappedItems.map((i) => [i.latitude!, i.longitude!]);

    L.polyline(routeCoords, {
      color: '#0891b2',
      weight: 3,
      opacity: 0.7,
      dashArray: '6, 6',
    }).addTo(layer);

    mappedItems.forEach((item, idx) => {
      const latlng: [number, number] = [item.latitude!, item.longitude!];
      const isAffected = item.status === 'AFFECTED' || item.status === 'DISRUPTED';
      const color = isAffected ? '#e11d48' : TYPE_COLORS[item.item_type.toUpperCase()] || '#475569';

      const icon = L.divIcon({
        className: 'custom-stop-pin',
        html: `<div style="
          width:26px;height:26px;border-radius:9999px;
          background:${color};color:#fff;
          display:flex;align-items:center;justify-content:center;
          font-size:11px;font-weight:800;
          border:2.5px solid #ffffff;
          box-shadow:0 4px 10px rgba(15,23,42,0.28);
        ">${idx + 1}</div>`,
        iconSize: [26, 26],
        iconAnchor: [13, 13],
      });

      const formatTime = (iso: string) => {
        if (!iso || !iso.includes('T')) return iso || '';
        const d = new Date(iso);
        return isNaN(d.getTime()) ? iso : d.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
      };

      L.marker(latlng, { icon })
        .bindPopup(
          `<div style="font-size:12px;min-width:175px;">
            <div style="font-size:10px;font-weight:800;color:${color};text-transform:uppercase;">Stop ${idx + 1} · ${item.item_type}</div>
            <div style="font-weight:800;color:#0f172a;margin-top:2px;">${item.title}</div>
            <div style="color:#64748b;font-size:11px;margin-top:3px;">${formatTime(item.start_time)}</div>
            <div style="color:#334155;font-size:11px;">${item.location}</div>
            <div style="margin-top:4px;font-weight:700;color:#0e7490;">Est. ₹${Math.round(item.estimated_cost || 0).toLocaleString()}</div>
          </div>`
        )
        .addTo(layer);
    });

    if (routeCoords.length > 1) {
      map.fitBounds(routeCoords, { padding: [40, 40], maxZoom: 13 });
    } else {
      map.setView(routeCoords[0], 12);
    }
  }, [items, origin, destination]);

  return (
    <div className="glass-card rounded-3xl overflow-hidden border border-slate-200 shadow-sm">
      <div className="px-5 py-3 border-b border-slate-200 flex items-center justify-between bg-white/80">
        <div>
          <h3 className="text-xs font-extrabold text-slate-900 uppercase tracking-wider">
            Live Itinerary Route Map
          </h3>
          <p className="text-[11px] text-slate-500">
            {origin} → {destination} · Numbered stops connected in chronological order
          </p>
        </div>
        <div className="flex items-center gap-2">
          <a
            href={`https://www.google.com/maps/dir/?api=1&origin=${encodeURIComponent(origin)}&destination=${encodeURIComponent(destination)}`}
            target="_blank"
            rel="noopener noreferrer"
            className="text-[10px] font-bold text-indigo-700 bg-indigo-50 hover:bg-indigo-100 px-2.5 py-1 rounded-full border border-indigo-200 transition-colors"
          >
            Google Maps ↗
          </a>
          <span className="text-[10px] font-mono font-bold text-cyan-800 bg-cyan-50 px-2.5 py-1 rounded-full border border-cyan-200">
            {items.length} Stops Mapped
          </span>
        </div>
      </div>
      <div ref={containerRef} className="w-full h-[300px]" />
    </div>
  );
};
