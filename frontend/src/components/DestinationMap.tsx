import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import { DestinationRecommendation } from '../types';

const ORIGIN_COORDS: Record<string, [number, number]> = {
  // Tamil Nadu & Puducherry
  Chennai: [13.0827, 80.2707],
  Coimbatore: [11.0168, 76.9558],
  Madurai: [9.9252, 78.1198],
  Trichy: [10.7905, 78.7047],
  Tiruchirappalli: [10.7905, 78.7047],
  Salem: [11.6643, 78.146],
  Erode: [11.341, 77.7172],
  Tirunelveli: [8.7139, 77.7567],
  Vellore: [12.9165, 79.1325],
  Thanjavur: [10.787, 79.1378],
  Kumbakonam: [10.9617, 79.3881],
  Kodaikanal: [10.2381, 77.4892],
  Ooty: [11.4102, 76.695],
  Coonoor: [11.353, 76.7959],
  Yercaud: [11.7753, 78.2093],
  Valparai: [10.327, 76.9554],
  Yelagiri: [12.5786, 78.6384],
  Mahabalipuram: [12.6269, 80.1927],
  Kanchipuram: [12.8342, 79.7036],
  Pondicherry: [11.9416, 79.8083],
  Rameshwaram: [9.2876, 79.3129],
  Kanyakumari: [8.0883, 77.5385],
  Tiruppur: [11.1085, 77.3411],
  Thoothukudi: [8.7642, 78.1348],
  Nagercoil: [8.1833, 77.4119],
  Dindigul: [10.3673, 77.9803],
  Karur: [10.9601, 78.0766],
  Hosur: [12.7409, 77.8253],
  Cuddalore: [11.748, 79.7714],
  Villupuram: [11.9401, 79.4861],
  Nagapattinam: [10.7672, 79.8449],
  Tenkasi: [8.959, 77.3152],
  Pollachi: [10.6609, 77.0048],
  Tiruvannamalai: [12.2253, 79.0747],
  Palani: [10.45, 77.52],
  Chidambaram: [11.3992, 79.6935],
  Karaikudi: [10.0735, 78.7732],
  // Other Indian Metros
  Bangalore: [12.9716, 77.5946],
  Mumbai: [19.076, 72.8777],
  Pune: [18.5204, 73.8567],
  Delhi: [28.6139, 77.209],
  Hyderabad: [17.385, 78.4867],
  Kolkata: [22.5726, 88.3639],
  Kochi: [9.9312, 76.2673],
  Ahmedabad: [23.0225, 72.5714],
  Goa: [15.2993, 74.124],
};

const TIER_COLORS: Record<string, string> = {
  MICRO: '#10b981',     // emerald
  BUDGET: '#0284c7',    // sky/cyan
  MID_RANGE: '#4f46e5', // indigo
  LUXURY: '#d97706',    // amber
};

const TIER_LABELS: Record<string, string> = {
  MICRO: 'Micro (≤₹2k)',
  BUDGET: 'Budget (₹2k–5.5k)',
  MID_RANGE: 'Mid-Range (₹5.5k–16k)',
  LUXURY: 'Luxury (₹16k+)',
};

interface DestinationMapProps {
  origin: string;
  originCoordsOverride?: [number, number] | null;
  recommendations: DestinationRecommendation[];
  allCatalogDestinations?: Array<{
    id: string;
    name: string;
    country: string;
    state?: string;
    latitude: number;
    longitude: number;
    average_cost: number;
    destination_type: string;
  }>;
  onSelectDestination: (rec: DestinationRecommendation) => void;
  onSelectCatalogDestination?: (destName: string, avgCost: number, destType: string) => void;
  selectedName?: string | null;
}

export const DestinationMap: React.FC<DestinationMapProps> = ({
  origin,
  originCoordsOverride = null,
  recommendations,
  allCatalogDestinations = [],
  onSelectDestination,
  onSelectCatalogDestination,
  selectedName,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [17.5, 79.0],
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

    const originKey = Object.keys(ORIGIN_COORDS).find(
      (k) => k.toLowerCase() === (origin || '').trim().toLowerCase()
    );
    const originCoords: [number, number] = originCoordsOverride || (originKey ? ORIGIN_COORDS[originKey] : [13.0827, 80.2707]);
    const bounds: [number, number][] = [originCoords];

    // Origin marker
    const originIcon = L.divIcon({
      className: 'custom-origin-pin',
      html: `<div style="width:18px;height:18px;border-radius:9999px;background:#0f172a;border:3px solid #38bdf8;box-shadow:0 0 0 5px rgba(56,189,248,0.28);"></div>`,
      iconSize: [18, 18],
      iconAnchor: [9, 9],
    });
    L.marker(originCoords, { icon: originIcon })
      .bindPopup(
        `<div style="font-size:12px;"><strong>Origin: ${origin || 'Chennai'}</strong><br/><span style="color:#64748b;">Starting location</span></div>`
      )
      .addTo(layer);

    const recNames = new Set(recommendations.map((r) => r.destination.name.toLowerCase()));

    // Subtle catalog background pins (for non-recommended places so the whole map is browsable)
    allCatalogDestinations.forEach((d) => {
      if (recNames.has(d.name.toLowerCase())) return;
      if (!d.latitude || !d.longitude) return;
      const tier =
        d.average_cost <= 2000 ? 'MICRO' : d.average_cost <= 5500 ? 'BUDGET' : d.average_cost <= 16000 ? 'MID_RANGE' : 'LUXURY';
      const color = TIER_COLORS[tier];
      const marker = L.circleMarker([d.latitude, d.longitude], {
        radius: 5,
        fillColor: color,
        color: '#ffffff',
        weight: 1.5,
        opacity: 0.7,
        fillOpacity: 0.45,
      });

      const popupEl = document.createElement('div');
      popupEl.style.fontSize = '12px';
      popupEl.style.minWidth = '155px';
      popupEl.innerHTML = `
        <div style="font-weight:800;color:#0f172a;">${d.name}</div>
        <div style="color:#64748b;font-size:11px;">${d.state || ''}, ${d.country}</div>
        <div style="margin-top:4px;font-weight:700;color:${color};">~₹${Math.round(d.average_cost).toLocaleString()} / person</div>
        <button data-plan-catalog="1" style="margin-top:6px;width:100%;padding:5px 8px;border-radius:8px;background:#0f172a;color:#fff;font-size:11px;font-weight:700;border:none;cursor:pointer;">
          Plan Trip Here →
        </button>
      `;
      const btn = popupEl.querySelector('[data-plan-catalog]');
      if (btn && onSelectCatalogDestination) {
        btn.addEventListener('click', () => onSelectCatalogDestination(d.name, d.average_cost, d.destination_type));
      }
      marker.bindPopup(popupEl).addTo(layer);
    });

    // Recommended destination pins + dashed connection lines from Origin
    recommendations.forEach((rec) => {
      const { destination, match_score, estimated_total_cost, distance_km, budget_tier, weather } = rec;
      if (!destination.latitude || !destination.longitude) return;

      const latlng: [number, number] = [destination.latitude, destination.longitude];
      bounds.push(latlng);

      const tier = budget_tier || (destination.average_cost <= 2000 ? 'MICRO' : destination.average_cost <= 5500 ? 'BUDGET' : destination.average_cost <= 16000 ? 'MID_RANGE' : 'LUXURY');
      const color = TIER_COLORS[tier] || '#0284c7';
      const isSelected = selectedName && selectedName.toLowerCase() === destination.name.toLowerCase();

      // Connection line
      L.polyline([originCoords, latlng], {
        color: isSelected ? '#0f172a' : color,
        weight: isSelected ? 2.5 : 1.5,
        opacity: isSelected ? 0.85 : 0.35,
        dashArray: '5, 6',
      }).addTo(layer);

      const pinIcon = L.divIcon({
        className: 'custom-dest-pin',
        html: `<div style="
          display:flex;align-items:center;justify-content:center;
          min-width:${isSelected ? '32px' : '26px'};height:${isSelected ? '32px' : '26px'};
          padding:0 6px;border-radius:9999px;
          background:${color};color:#fff;
          font-size:10px;font-weight:800;
          border:2.5px solid ${isSelected ? '#0f172a' : '#ffffff'};
          box-shadow:0 4px 12px rgba(15,23,42,0.28);
          white-space:nowrap;
        ">${match_score}%</div>`,
        iconSize: [30, 30],
        iconAnchor: [15, 15],
      });

      const popupEl = document.createElement('div');
      popupEl.style.fontSize = '12px';
      popupEl.style.minWidth = '185px';
      popupEl.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <strong style="color:#0f172a;font-size:13px;">${destination.name}</strong>
          <span style="background:${color};color:#fff;padding:2px 6px;border-radius:9999px;font-size:10px;font-weight:800;">${match_score}%</span>
        </div>
        <div style="color:#64748b;font-size:11px;margin-top:2px;">${destination.state || ''}, ${destination.country}</div>
        <div style="margin-top:6px;padding-top:6px;border-top:1px solid #e2e8f0;font-size:11px;color:#334155;">
          <div><strong>Est. Cost:</strong> ₹${Math.round(estimated_total_cost || 0).toLocaleString()}</div>
          ${distance_km !== undefined ? `<div><strong>Distance:</strong> ${distance_km} km from ${origin}</div>` : ''}
          ${weather ? `<div><strong>Weather:</strong> ${weather.temp_celsius}°C · ${weather.condition}</div>` : ''}
        </div>
        <button data-plan-btn="1" style="margin-top:8px;width:100%;padding:6px 10px;border-radius:8px;background:linear-gradient(90deg,#0891b2,#4f46e5);color:#fff;font-size:11px;font-weight:800;border:none;cursor:pointer;">
          Plan Trip to ${destination.name} →
        </button>
        ${rec.maps_directions_url ? `<a href="${rec.maps_directions_url}" target="_blank" rel="noopener noreferrer" style="display:block;margin-top:5px;text-align:center;color:#0284c7;font-size:10px;font-weight:700;text-decoration:none;">Open Route in Google Maps ↗</a>` : ''}
      `;
      const btn = popupEl.querySelector('[data-plan-btn]');
      if (btn) {
        btn.addEventListener('click', () => onSelectDestination(rec));
      }

      L.marker(latlng, { icon: pinIcon })
        .bindPopup(popupEl)
        .addTo(layer);
    });

    if (bounds.length > 1) {
      map.fitBounds(bounds, { padding: [45, 45], maxZoom: 9 });
    } else {
      map.setView(originCoords, 6);
    }
  }, [origin, originCoordsOverride, recommendations, allCatalogDestinations, selectedName]);

  return (
    <div className="glass-card rounded-3xl overflow-hidden border border-slate-200 shadow-sm">
      <div className="px-5 py-3 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2 bg-white/80">
        <div>
          <h3 className="text-xs font-extrabold text-slate-900 uppercase tracking-wider">
            Interactive Destination & Budget Map
          </h3>
          <p className="text-[11px] text-slate-500">
            Click any pin to inspect costs & weather, or jump straight into trip planning.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-[10px] font-bold">
          {Object.entries(TIER_COLORS).map(([tier, color]) => (
            <span key={tier} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
              <span className="w-2 h-2 rounded-full" style={{ backgroundColor: color }} />
              {TIER_LABELS[tier]}
            </span>
          ))}
        </div>
      </div>
      <div ref={containerRef} className="w-full h-[380px] sm:h-[430px]" />
    </div>
  );
};
