import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Calendar, Sparkles, MapPin, DollarSign, Users, ArrowRight, RefreshCw } from 'lucide-react';
import { api } from '../api/client';

export const PlanPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();

  const initialData = location.state?.tripData || {
    title: 'Pondicherry Peaceful Day Escape',
    origin: 'Chennai',
    destination: 'Pondicherry',
    start_date: '2026-09-12',
    end_date: '2026-09-12',
    traveler_count: 3,
    budget: 3000,
    currency: 'INR',
    trip_type: 'DAY_TRIP',
    primary_goal: 'Peaceful day trip with two friends along East Coast Road'
  };

  const [formData, setFormData] = useState(initialData);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev: any) => ({
      ...prev,
      [name]: name === 'traveler_count' || name === 'budget' ? Number(value) : value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await api.createTrip(formData);
      if (res.success && res.data) {
        navigate(`/manage?tripId=${res.data.id}`);
      } else {
        setError(res.error?.message || 'Failed to create trip');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error generating trip itinerary');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-extrabold">
          <Calendar className="w-3.5 h-3.5 text-cyan-600" />
          <span>Mode 2 — Autonomous Itinerary Planning</span>
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900">
          Configure Your Journey
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
          Our Autonomous Planner & Optimizer Agents will generate a chronological itinerary, calculate multi-objective budget scores, and construct inter-dependency graphs.
        </p>
      </div>

      <div className="glass-card p-8 rounded-3xl border border-slate-200 space-y-6">
        
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            <div className="md:col-span-2">
              <label className="block text-xs font-bold text-slate-700 mb-1">Trip Title</label>
              <input
                type="text"
                name="title"
                value={formData.title}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs sm:text-sm px-4 py-3 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Origin City</label>
              <input
                type="text"
                name="origin"
                value={formData.origin}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Destination City</label>
              <input
                type="text"
                name="destination"
                value={formData.destination}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Start Date</label>
              <input
                type="date"
                name="start_date"
                value={formData.start_date}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">End Date</label>
              <input
                type="date"
                name="end_date"
                value={formData.end_date}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Budget (INR ₹)</label>
              <input
                type="number"
                name="budget"
                value={formData.budget}
                onChange={handleChange}
                required
                min={500}
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Travelers Count</label>
              <input
                type="number"
                name="traveler_count"
                value={formData.traveler_count}
                onChange={handleChange}
                required
                min={1}
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-xs font-bold text-slate-700 mb-1">Primary Travel Goal & Preferences</label>
              <textarea
                name="primary_goal"
                value={formData.primary_goal}
                onChange={handleChange}
                rows={2}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>

          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-4 rounded-2xl bg-gradient-to-r from-cyan-600 via-sky-600 to-indigo-600 hover:opacity-95 text-white font-extrabold text-sm shadow-md shadow-cyan-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
          >
            {loading ? (
              <>
                <RefreshCw className="w-5 h-5 animate-spin" />
                <span>Orchestrating AI Agents & Building Itinerary...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5 text-white" />
                <span>Generate Autonomous Itinerary</span>
              </>
            )}
          </button>

        </form>

      </div>
    </div>
  );
};
