import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Compass, Calendar, ShieldCheck, MapPin, Plus, ArrowRight, ShieldAlert, CheckCircle2, DollarSign } from 'lucide-react';
import { Trip } from '../types';
import { api } from '../api/client';

export const DashboardPage: React.FC = () => {
  const [trips, setTrips] = useState<Trip[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchTrips();
  }, []);

  const fetchTrips = async () => {
    try {
      const res = await api.getUserTrips();
      if (res.success && res.data) {
        setTrips(res.data);
      }
    } catch (err) {
      console.error('Error fetching trips:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'DISRUPTED':
        return <span className="px-2.5 py-1 rounded-md text-[10px] font-extrabold bg-rose-100 text-rose-800 border border-rose-200 flex items-center gap-1"><ShieldAlert className="w-3 h-3" /> DISRUPTED</span>;
      case 'RECOVERED':
        return <span className="px-2.5 py-1 rounded-md text-[10px] font-extrabold bg-indigo-100 text-indigo-800 border border-indigo-200 flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> RECOVERED (V2)</span>;
      default:
        return <span className="px-2.5 py-1 rounded-md text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">HEALTHY</span>;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Top Banner */}
      <div className="glass-card p-6 sm:p-8 rounded-3xl border border-slate-200 bg-gradient-to-r from-white via-sky-50/50 to-indigo-50/40 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 shadow-sm">
        <div>
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-bold mb-2">
            <span>Autonomous Intelligence Platform</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">
            Agentic Travel Command Center
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 mt-1 max-w-xl">
            Real-time travel orchestration, dependency mapping, and autonomous disruption management.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            to="/explore"
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold border border-slate-300 transition-colors shadow-sm"
          >
            <Compass className="w-4 h-4 text-cyan-600" />
            <span>Explore Mode 1</span>
          </Link>

          <Link
            to="/plan"
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-cyan-600 to-indigo-600 hover:opacity-95 text-white text-xs font-extrabold shadow-md shadow-cyan-600/20 transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Create New Trip</span>
          </Link>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        
        <div className="glass-card p-5 rounded-2xl border border-slate-200 space-y-1">
          <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total Active Trips</div>
          <div className="text-2xl font-extrabold text-slate-900">{trips.length}</div>
          <div className="text-[10px] text-cyan-700 font-bold">Synchronized in DB</div>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-slate-200 space-y-1">
          <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Autonomous Trip Health</div>
          <div className="text-2xl font-extrabold text-emerald-600">92%</div>
          <div className="text-[10px] text-emerald-700 font-bold">Dependencies satisfied</div>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-slate-200 space-y-1">
          <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Active Disruptions</div>
          <div className="text-2xl font-extrabold text-amber-600">
            {trips.filter((t) => t.status === 'DISRUPTED').length}
          </div>
          <div className="text-[10px] text-amber-700 font-bold">Monitored in real-time</div>
        </div>

        <div className="glass-card p-5 rounded-2xl border border-slate-200 space-y-1">
          <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Total Managed Budget</div>
          <div className="text-2xl font-extrabold text-cyan-700">
            ₹{trips.reduce((acc, t) => acc + (t.budget || 0), 0).toLocaleString()}
          </div>
          <div className="text-[10px] text-cyan-800 font-bold">Optimization engine active</div>
        </div>

      </div>

      {/* Trips Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Calendar className="w-5 h-5 text-cyan-600" />
            <span>Your Managed Journeys</span>
          </h2>
          <span className="text-xs text-slate-500 font-medium">{trips.length} trips stored</span>
        </div>

        {loading ? (
          <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs">
            Loading managed trips...
          </div>
        ) : trips.length === 0 ? (
          <div className="p-12 text-center glass-card rounded-2xl space-y-3">
            <div className="text-slate-600 text-sm">No trips created yet.</div>
            <Link
              to="/plan"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-cyan-600 text-white text-xs font-bold shadow-md"
            >
              Plan Your First Trip
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {trips.map((trip) => (
              <div
                key={trip.id}
                onClick={() => navigate(`/manage?tripId=${trip.id}`)}
                className="glass-card glass-card-hover p-6 rounded-2xl border border-slate-200 space-y-4 cursor-pointer"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] text-cyan-700 font-extrabold uppercase tracking-wider">
                        {trip.trip_type.replace('_', ' ')}
                      </span>
                      {getStatusBadge(trip.status)}
                    </div>
                    <h3 className="text-lg font-extrabold text-slate-900 mt-1">
                      {trip.title}
                    </h3>
                  </div>

                  <div className="text-right">
                    <div className="text-base font-extrabold text-cyan-700">
                      ₹{trip.budget?.toLocaleString()}
                    </div>
                    <div className="text-[10px] text-slate-500 font-bold uppercase">Budget</div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs text-slate-600 pt-2 border-t border-slate-200">
                  <div>
                    <span className="text-slate-400 block text-[10px] uppercase font-bold">Origin ➔ Destination</span>
                    <span className="text-slate-900 font-bold">{trip.origin} ➔ {trip.destination}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block text-[10px] uppercase font-bold">Travelers</span>
                    <span className="text-slate-900 font-bold">{trip.traveler_count} Traveler(s)</span>
                  </div>
                </div>

                <div className="flex items-center justify-between text-xs pt-2">
                  <span className="text-slate-600 text-[11px] truncate max-w-[70%]">
                    Goal: <span className="text-slate-800 italic font-medium">"{trip.primary_goal}"</span>
                  </span>
                  <span className="text-cyan-700 font-extrabold flex items-center gap-1 group-hover:translate-x-1 transition-transform">
                    <span>Manage</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
