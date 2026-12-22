import React from 'react';
import { Plane, Car, Hotel, Utensils, Compass, Clock, MapPin, AlertCircle, CheckCircle, Coffee, Bus } from 'lucide-react';
import { ItineraryItem } from '../types';

interface TimelineViewProps {
  items: ItineraryItem[];
}

export const TimelineView: React.FC<TimelineViewProps> = ({ items }) => {
  if (!items || items.length === 0) {
    return (
      <div className="p-8 text-center glass-card rounded-2xl text-slate-500 text-xs">
        No itinerary items available.
      </div>
    );
  }

  const getItemIcon = (type: string) => {
    switch (type.toUpperCase()) {
      case 'FLIGHT':
        return <Plane className="w-4 h-4 text-sky-600" />;
      case 'BUS':
        return <Bus className="w-4 h-4 text-amber-600" />;
      case 'TAXI':
      case 'CAR':
        return <Car className="w-4 h-4 text-cyan-600" />;
      case 'HOTEL':
        return <Hotel className="w-4 h-4 text-indigo-600" />;
      case 'RESTAURANT':
        return <Utensils className="w-4 h-4 text-emerald-600" />;
      case 'COFFEE':
        return <Coffee className="w-4 h-4 text-amber-700" />;
      default:
        return <Compass className="w-4 h-4 text-purple-600" />;
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status.toUpperCase()) {
      case 'CONFIRMED':
      case 'RECOVERED':
        return <span className="px-2 py-0.5 rounded text-[10px] font-extrabold bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center gap-1"><CheckCircle className="w-3 h-3" /> CONFIRMED V2</span>;
      case 'AFFECTED':
      case 'DISRUPTED':
        return <span className="px-2 py-0.5 rounded text-[10px] font-extrabold bg-rose-100 text-rose-800 border border-rose-200 flex items-center gap-1"><AlertCircle className="w-3 h-3" /> AFFECTED</span>;
      default:
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700 border border-slate-200">SCHEDULED</span>;
    }
  };

  const formatTime = (isoString: string) => {
    if (!isoString) return '';
    if (!isoString.includes('T')) return isoString;
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return isoString;
    }
  };

  return (
    <div className="space-y-4">
      {items.map((item, index) => (
        <div
          key={item.id || index}
          className="relative pl-6 pb-6 last:pb-0 group"
        >
          {/* Vertical Connecting Line */}
          {index !== items.length - 1 && (
            <div className="absolute left-[13px] top-7 bottom-0 w-[2px] bg-slate-200 group-hover:bg-cyan-500/40 transition-colors" />
          )}

          {/* Timeline Dot Icon */}
          <div className="absolute left-0 top-1.5 w-7 h-7 rounded-full bg-white border border-slate-300 flex items-center justify-center shadow-sm">
            {getItemIcon(item.item_type)}
          </div>

          {/* Item Content Card */}
          <div className="glass-card glass-card-hover p-5 rounded-2xl ml-3">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-[11px] font-extrabold text-cyan-800 font-mono flex items-center gap-1">
                    <Clock className="w-3 h-3 text-cyan-600" />
                    {formatTime(item.start_time)} - {formatTime(item.end_time)}
                  </span>
                  {getStatusBadge(item.status)}
                </div>

                <h4 className="text-sm font-extrabold text-slate-900 mt-1">
                  {item.title}
                </h4>

                {item.description && (
                  <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                    {item.description}
                  </p>
                )}

                <div className="flex items-center gap-4 mt-2.5 text-[11px] text-slate-500 font-medium">
                  <span className="flex items-center gap-1">
                    <MapPin className="w-3 h-3 text-rose-500" />
                    {item.location}
                  </span>
                  {item.provider && (
                    <span className="text-slate-600">
                      Provider: <strong className="text-slate-900 font-bold">{item.provider}</strong>
                    </span>
                  )}
                </div>
              </div>

              <div className="text-right">
                <div className="text-base font-extrabold text-cyan-800">
                  ₹{item.estimated_cost?.toLocaleString()}
                </div>
                <div className="text-[10px] text-slate-400 uppercase font-bold tracking-wider mt-0.5">
                  Est. Cost
                </div>
              </div>
            </div>
          </div>

        </div>
      ))}
    </div>
  );
};
