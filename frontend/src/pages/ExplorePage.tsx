import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Compass, Sparkles, MapPin, CheckCircle2, ArrowRight, Clock, DollarSign, Tag, RefreshCw, Sun, CloudRain, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';
import { ExtractedGoal, DestinationRecommendation } from '../types';

export const ExplorePage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [prompt, setPrompt] = useState(
    searchParams.get('prompt') ||
    "I have Saturday free, ₹3,000, I'm in Mumbai and I want to get out of the city with two friends for a peaceful getaway."
  );

  const [goal, setGoal] = useState<ExtractedGoal | null>(null);
  const [recommendations, setRecommendations] = useState<DestinationRecommendation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (prompt) {
      handleAnalyzeGoal();
    }
  }, []);

  const handleAnalyzeGoal = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setError('');
    setLoading(true);
    try {
      // Step 1: Parse Natural Language Goal
      const goalRes = await api.parseGoal(prompt);
      if (goalRes.success && goalRes.data) {
        setGoal(goalRes.data);
        
        // Step 2: Recommend Destinations (Dynamically calculates real distance & weather for ANY typed origin)
        const recsRes = await api.recommendDestinations(goalRes.data);
        if (recsRes.success && recsRes.data) {
          setRecommendations(recsRes.data);
        }
      }
    } catch (err: any) {
      setError('Failed to analyze travel goal. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectDestination = (rec: DestinationRecommendation) => {
    const tripData = {
      title: `${rec.destination.name} ${goal?.trip_type === 'DAY_TRIP' ? 'Day Trip' : 'Getaway'}`,
      origin: goal?.origin || 'Chennai',
      destination: rec.destination.name,
      start_date: '2026-09-12',
      end_date: goal?.duration === '1 day' ? '2026-09-12' : '2026-09-15',
      traveler_count: goal?.traveler_count || 1,
      budget: goal?.budget || 3000,
      currency: 'INR',
      trip_type: goal?.trip_type || 'DAY_TRIP',
      primary_goal: prompt
    };

    navigate('/plan', { state: { tripData } });
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Top Banner */}
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-extrabold">
          <Compass className="w-3.5 h-3.5 text-cyan-600" />
          <span>Mode 1 — Location Distance & Weather Discovery Engine</span>
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900">
          Where should your journey take you?
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
          Type ANY origin location, budget, and travel duration. Our agent calculates real geographical distance, weather forecasts, and tailored attractions for your exact destination.
        </p>
      </div>

      {/* Goal Input Box */}
      <div className="glass-card p-6 rounded-3xl border border-slate-200 space-y-4 shadow-sm">
        <form onSubmit={handleAnalyzeGoal} className="space-y-3">
          <label className="block text-xs font-bold text-slate-800 uppercase tracking-wider">
            Natural Language Travel Goal & Starting Location
          </label>
          <div className="flex flex-col sm:flex-row gap-2">
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              rows={2}
              className="w-full bg-slate-50 text-slate-900 text-xs sm:text-sm p-3.5 rounded-2xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
            />
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-3.5 rounded-2xl bg-gradient-to-r from-cyan-600 to-indigo-600 hover:opacity-95 text-white font-extrabold text-xs sm:text-sm shadow-md shadow-cyan-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50 whitespace-nowrap"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Analyzing Location & Weather...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Discover Destinations</span>
                </>
              )}
            </button>
          </div>
        </form>

        {/* Extracted Parameters Badge Row */}
        {goal && (
          <div className="pt-4 border-t border-slate-200 space-y-2">
            <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
              Autonomous Location & Constraint Parsing:
            </div>
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Origin City: <strong className="text-cyan-700 font-extrabold">{goal.origin}</strong>
              </span>
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Budget: <strong className="text-cyan-700 font-extrabold">₹{goal.budget?.toLocaleString()}</strong>
              </span>
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Travelers: <strong className="text-cyan-700 font-extrabold">{goal.traveler_count}</strong>
              </span>
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Duration: <strong className="text-cyan-700 font-extrabold">{goal.duration}</strong>
              </span>
              {goal.preferences?.map((tag, i) => (
                <span key={i} className="px-3 py-1 rounded-xl bg-cyan-50 border border-cyan-200 text-cyan-800 font-extrabold shadow-sm">
                  #{tag}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Recommendations Cards */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <MapPin className="w-5 h-5 text-cyan-600" />
            <span>Tailored Candidate Destinations ({recommendations.length})</span>
          </h2>
          <span className="text-xs text-slate-500 font-medium">Calculated from {goal?.origin || 'your origin city'}</span>
        </div>

        {loading ? (
          <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs font-semibold">
            Calculating real geographic distance matrix & seasonal weather forecasts...
          </div>
        ) : recommendations.length === 0 ? (
          <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs">
            Enter a travel goal above to discover tailored destinations.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {recommendations.map((rec, idx) => (
              <div
                key={rec.destination.id || idx}
                className="glass-card glass-card-hover p-6 rounded-3xl border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm"
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-cyan-100 text-cyan-800 border border-cyan-200">
                          {rec.destination.destination_type}
                        </span>
                        <span className="text-xs text-slate-500 font-semibold">{rec.destination.state}, {rec.destination.country}</span>
                      </div>
                      <h3 className="text-xl font-extrabold text-slate-900 mt-1">
                        {rec.destination.name}
                      </h3>
                    </div>

                    <div className="px-3 py-1 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 text-white font-extrabold text-sm shadow-sm">
                      {rec.match_score}% Match
                    </div>
                  </div>

                  <p className="text-xs text-slate-600 leading-relaxed">
                    {rec.destination.description}
                  </p>

                  {/* Travel Distance & Weather Card */}
                  <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 text-xs">
                    <div className="flex items-center justify-between font-bold text-slate-800 text-[11px]">
                      <span className="flex items-center gap-1.5 text-cyan-800">
                        <Clock className="w-3.5 h-3.5 text-cyan-600" />
                        {rec.estimated_travel_time}
                      </span>
                      {rec.distance_km && (
                        <span className="px-2 py-0.5 rounded bg-white text-slate-700 font-mono text-[10px] border border-slate-200">
                          {rec.distance_km} km away
                        </span>
                      )}
                    </div>

                    {rec.weather && (
                      <div className="pt-2 border-t border-slate-200/80 space-y-1">
                        <div className="flex items-center gap-1.5 text-amber-700 font-extrabold text-[11px]">
                          <Sun className="w-3.5 h-3.5 text-amber-500" />
                          <span>{rec.weather.condition} ({rec.weather.temp_celsius}°C)</span>
                        </div>
                        <p className="text-[10px] text-slate-500 leading-snug font-medium">
                          {rec.weather.weather_advice}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Tailored Places Preview */}
                  {rec.destination.places && rec.destination.places.length > 0 && (
                    <div className="pt-2 space-y-1.5">
                      <div className="text-[10px] font-extrabold text-slate-400 uppercase tracking-wider">
                        Tailored Points of Interest:
                      </div>
                      <div className="space-y-1">
                        {rec.destination.places.map((place, pIdx) => (
                          <div key={pIdx} className="text-xs text-slate-700 flex items-center justify-between bg-white p-2 rounded-xl border border-slate-200">
                            <span className="font-bold text-[11px] text-slate-900 truncate max-w-[70%]">{place.name}</span>
                            <span className="text-[10px] font-extrabold text-cyan-700">₹{place.estimated_cost}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                <div className="pt-4 border-t border-slate-200 flex items-center justify-between">
                  <div className="text-xs text-slate-600">
                    Est. Total: <strong className="text-cyan-800 font-extrabold text-sm">₹{rec.estimated_total_cost?.toLocaleString()}</strong>
                  </div>

                  <button
                    onClick={() => handleSelectDestination(rec)}
                    className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-indigo-600 hover:opacity-95 text-white font-bold text-xs shadow-md shadow-cyan-600/20 transition-all"
                  >
                    <span>Plan Trip</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
