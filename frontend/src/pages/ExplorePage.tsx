import React, { useState, useEffect, useMemo } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Compass, Sparkles, MapPin, ArrowRight, Clock, RefreshCw, Sun, Filter, Navigation, ExternalLink, AlertCircle, CheckCircle2 } from 'lucide-react';
import { api } from '../api/client';
import { ExtractedGoal, DestinationRecommendation, Destination } from '../types';
import { DestinationMap } from '../components/DestinationMap';

const QUICK_PROMPTS = [
  { label: 'Beach Escape (₹12k)', prompt: "Beach trip with friends from Chennai budget 12000 for 3 days" },
  { label: 'Hill Station Nature (₹12k)', prompt: "Peaceful hill station nature retreat from Coimbatore budget 12000 for 3 days" },
  { label: 'Spiritual & Heritage (₹8k)', prompt: "Spiritual temple and heritage journey from Madurai budget 8000 for 2 days" },
  { label: 'Adventure & Trek (₹15k)', prompt: "Adventure trekking and river rafting trip from Bangalore budget 15000 for 3 days" },
  { label: 'Food & Cafés (₹10k)', prompt: "Food and cafe lovers weekend from Hyderabad budget 10000 for 2 days" },
  { label: 'Luxury Party / Nightlife (₹50k)', prompt: "Luxury shopping and nightlife party trip from Mumbai budget 50000 for 4 days" },
  { label: 'International Escape (₹60k)', prompt: "4-day international beach and food trip from Chennai budget 60000" },
];

const TIER_STYLES: Record<string, { label: string; cls: string }> = {
  MICRO: { label: 'Micro', cls: 'bg-emerald-100 text-emerald-800 border-emerald-200' },
  BUDGET: { label: 'Budget', cls: 'bg-sky-100 text-sky-800 border-sky-200' },
  MID_RANGE: { label: 'Mid-Range', cls: 'bg-indigo-100 text-indigo-800 border-indigo-200' },
  LUXURY: { label: 'Luxury', cls: 'bg-amber-100 text-amber-800 border-amber-200' },
};

export const ExplorePage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [prompt, setPrompt] = useState(
    searchParams.get('prompt') ||
    "Weekend trip from Chennai for 3 days with ₹15,000 budget, looking for nature, heritage, or peaceful beaches."
  );

  const [goal, setGoal] = useState<ExtractedGoal | null>(null);
  const [recommendations, setRecommendations] = useState<DestinationRecommendation[]>([]);
  const [catalog, setCatalog] = useState<Destination[]>([]);
  const [tierFilter, setTierFilter] = useState<string>('ALL');
  const [selectedName, setSelectedName] = useState<string | null>(null);
  const [originOverride, setOriginOverride] = useState<{ name: string; lat: number; lon: number; provider: string } | null>(null);
  const [locating, setLocating] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getDestinations()
      .then((res) => {
        if (res.success && res.data) setCatalog(res.data);
      })
      .catch(() => {});
    if (prompt) {
      handleAnalyzeGoal(undefined, prompt);
    }
  }, []);

  const handleAnalyzeGoal = async (
    e?: React.FormEvent,
    overridePrompt?: string,
    overrideLoc?: { name: string; lat: number; lon: number; provider: string } | null
  ) => {
    if (e) e.preventDefault();
    const activePrompt = (overridePrompt ?? prompt).trim();
    if (!activePrompt) return;
    setError('');
    setLoading(true);
    try {
      const goalRes = await api.parseGoal(activePrompt);
      if (goalRes.success && goalRes.data) {
        let parsed = goalRes.data;
        // Only apply stored GPS override when explicitly triggered by GPS button.
        // If user types a new city in the prompt, respect the NEW city!
        const promptMentionsCity = /\b(?:from|in|at|starting from|leaving|based in|near)\s+[a-z]{3,}/i.test(activePrompt);
        const locToUse = overrideLoc !== undefined
          ? overrideLoc
          : (promptMentionsCity ? null : originOverride);

        if (overrideLoc === undefined && promptMentionsCity && originOverride) {
          setOriginOverride(null);
        }

        if (locToUse) {
          parsed = {
            ...parsed,
            origin: locToUse.name,
            origin_lat: locToUse.lat,
            origin_lon: locToUse.lon,
          };
        } else if (parsed.origin) {
          try {
            const locRes = await api.resolveLocation({ query: parsed.origin });
            if (locRes.success && locRes.data) {
              parsed = {
                ...parsed,
                origin: locRes.data.name || parsed.origin,
                origin_lat: locRes.data.latitude,
                origin_lon: locRes.data.longitude,
              };
            }
          } catch {}
        }
        setGoal(parsed);
        const recsRes = await api.recommendDestinations(parsed);
        if (recsRes.success && recsRes.data) {
          setRecommendations(recsRes.data);
          setTierFilter('ALL');
        }
      }
    } catch {
      setError('Failed to analyze travel goal. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleUseCurrentLocation = () => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser.');
      return;
    }
    setLocating(true);
    setError('');
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { latitude, longitude } = pos.coords;
          const res = await api.resolveLocation({ latitude, longitude });
          const loc = res.success && res.data
            ? { name: res.data.name, lat: res.data.latitude, lon: res.data.longitude, provider: res.data.provider }
            : { name: 'Current Location', lat: latitude, lon: longitude, provider: 'gps' };
          setOriginOverride(loc);
          const updatedPrompt = prompt.match(/\b(?:in|from|at)\s+[A-Za-z ]+/i)
            ? prompt.replace(/\b(?:in|from|at)\s+[A-Za-z]+/i, `from ${loc.name}`)
            : `Trip from ${loc.name} — ${prompt}`;
          setPrompt(updatedPrompt);
          await handleAnalyzeGoal(undefined, updatedPrompt, loc);
        } catch {
          setError('Could not resolve your GPS location. Please type your city manually.');
        } finally {
          setLocating(false);
        }
      },
      () => {
        setLocating(false);
        setError('Location permission denied. Type your starting city (e.g., Madurai, Coimbatore, Trichy) instead.');
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  };

  const filteredRecs = useMemo(() => {
    if (tierFilter === 'ALL') return recommendations;
    return recommendations.filter((r) => r.budget_tier === tierFilter);
  }, [recommendations, tierFilter]);

  const handleSelectDestination = (rec: DestinationRecommendation) => {
    const days = parseInt((goal?.duration || '1').match(/\d+/)?.[0] || '1', 10);
    const startDate = '2026-09-12';
    const endDateObj = new Date('2026-09-12T00:00:00');
    endDateObj.setDate(endDateObj.getDate() + Math.max(0, days - 1));
    const endDate = endDateObj.toISOString().slice(0, 10);

    const tripData = {
      title: `${rec.destination.name} ${days <= 1 ? 'Day Trip' : `${days}-Day Getaway`}`,
      origin: originOverride?.name || goal?.origin || 'Chennai',
      origin_lat: originOverride?.lat ?? goal?.origin_lat,
      origin_lon: originOverride?.lon ?? goal?.origin_lon,
      destination: rec.destination.name,
      start_date: startDate,
      end_date: endDate,
      traveler_count: goal?.traveler_count || 1,
      budget: goal?.budget || Math.max(1500, Math.round(rec.estimated_total_cost || 3000)),
      currency: 'INR',
      trip_type: rec.destination.destination_type === 'INTERNATIONAL' ? 'INTERNATIONAL' : (goal?.trip_type || (days <= 1 ? 'DAY_TRIP' : 'DOMESTIC')),
      primary_goal: prompt
    };
    navigate('/plan', { state: { tripData } });
  };

  const handleSelectCatalogDestination = (destName: string, avgCost: number, destType: string) => {
    const isIntl = destType === 'INTERNATIONAL';
    const days = isIntl ? 4 : destType === 'NEARBY' ? 1 : 3;
    const startDate = '2026-09-12';
    const endDateObj = new Date('2026-09-12T00:00:00');
    endDateObj.setDate(endDateObj.getDate() + Math.max(0, days - 1));
    const travelers = goal?.traveler_count || 1;
    navigate('/plan', {
      state: {
        tripData: {
          title: `${destName} ${days <= 1 ? 'Day Escape' : `${days}-Day Trip`}`,
          origin: goal?.origin || 'Chennai',
          destination: destName,
          start_date: startDate,
          end_date: endDateObj.toISOString().slice(0, 10),
          traveler_count: travelers,
          budget: Math.round(avgCost * travelers),
          currency: 'INR',
          trip_type: isIntl ? 'INTERNATIONAL' : destType === 'NEARBY' ? 'DAY_TRIP' : 'DOMESTIC',
          primary_goal: `Explore ${destName} comfortably within budget.`
        }
      }
    });
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Top Banner */}
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-extrabold">
          <Compass className="w-3.5 h-3.5 text-cyan-600" />
          <span>Mode 1 — {catalog.length || 30}+ Destinations Across Every Budget Tier</span>
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900">
          Where should your journey take you?
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
          Type any starting city, duration, vibe, and budget (from ₹900 micro-trips to ₹80,000+ international luxury). Explore matches right on the interactive map and launch planning in one click.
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
              type="button"
              onClick={handleUseCurrentLocation}
              disabled={locating}
              className="px-4 py-3.5 rounded-2xl bg-white hover:bg-cyan-50 text-cyan-800 border border-cyan-300 font-bold text-xs flex items-center justify-center gap-1.5 shadow-sm transition-colors disabled:opacity-50 whitespace-nowrap"
              title="Detect your live GPS location via Google Maps / OpenStreetMap"
            >
              <Navigation className={`w-4 h-4 text-cyan-600 ${locating ? 'animate-pulse' : ''}`} />
              <span>{locating ? 'Locating...' : 'Use GPS Location'}</span>
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-3.5 rounded-2xl bg-gradient-to-r from-cyan-600 to-indigo-600 hover:opacity-95 text-white font-extrabold text-xs sm:text-sm shadow-md shadow-cyan-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50 whitespace-nowrap"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Analyzing...</span>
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

        {/* Quick Budget & Region Prompts */}
        <div className="flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((qp) => (
            <button
              key={qp.label}
              type="button"
              onClick={() => {
                setPrompt(qp.prompt);
                handleAnalyzeGoal(undefined, qp.prompt);
              }}
              className="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-cyan-50 hover:text-cyan-800 hover:border-cyan-300 text-slate-700 border border-slate-200 text-[11px] font-bold transition-colors"
            >
              {qp.label}
            </button>
          ))}
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        {/* Extracted Parameters Badge Row */}
        {goal && (
          <div className="pt-4 border-t border-slate-200 space-y-2">
            <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
              Parsed Travel Constraints:
            </div>
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Origin: <strong className="text-cyan-700 font-extrabold">{goal.origin}</strong>
              </span>
              {goal.destination && (
                <span className="px-3 py-1 rounded-xl bg-white border border-cyan-300 text-slate-700 font-semibold shadow-sm">
                  Target: <strong className="text-indigo-700 font-extrabold">{goal.destination}</strong>
                </span>
              )}
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Budget: <strong className="text-cyan-700 font-extrabold">₹{goal.budget?.toLocaleString()}</strong>
              </span>
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Travelers: <strong className="text-cyan-700 font-extrabold">{goal.traveler_count}</strong>
              </span>
              <span className="px-3 py-1 rounded-xl bg-white border border-slate-200 text-slate-700 font-semibold shadow-sm">
                Duration: <strong className="text-cyan-700 font-extrabold">{goal.duration}</strong>
              </span>
              {goal.budget_tier && TIER_STYLES[goal.budget_tier] && (
                <span className={`px-3 py-1 rounded-xl border font-extrabold shadow-sm ${TIER_STYLES[goal.budget_tier].cls}`}>
                  Tier: {TIER_STYLES[goal.budget_tier].label}
                </span>
              )}
              {goal.preferences?.map((tag, i) => (
                <span key={i} className="px-3 py-1 rounded-xl bg-cyan-50 border border-cyan-200 text-cyan-800 font-extrabold shadow-sm">
                  #{tag}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Interactive Destination & Budget Map */}
      <DestinationMap
        origin={originOverride?.name || goal?.origin || 'Chennai'}
        originCoordsOverride={
          goal?.origin_lat !== undefined && goal?.origin_lon !== undefined
            ? [goal.origin_lat, goal.origin_lon]
            : originOverride
            ? [originOverride.lat, originOverride.lon]
            : null
        }
        recommendations={filteredRecs}
        allCatalogDestinations={catalog}
        onSelectDestination={handleSelectDestination}
        onSelectCatalogDestination={handleSelectCatalogDestination}
        selectedName={selectedName}
      />

      {/* Recommendations Header & Budget Tier Filter */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <MapPin className="w-5 h-5 text-cyan-600" />
            <span>Ranked Candidate Destinations ({filteredRecs.length})</span>
          </h2>
          <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-bold">
            <Filter className="w-3.5 h-3.5 text-slate-400 mr-1" />
            {['ALL', 'MICRO', 'BUDGET', 'MID_RANGE', 'LUXURY'].map((tier) => (
              <button
                key={tier}
                type="button"
                onClick={() => setTierFilter(tier)}
                className={`px-3 py-1 rounded-full border transition-colors ${
                  tierFilter === tier
                    ? 'bg-slate-900 text-white border-slate-900'
                    : 'bg-white text-slate-600 border-slate-200 hover:border-cyan-400'
                }`}
              >
                {tier === 'ALL' ? 'All Budgets' : TIER_STYLES[tier].label}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs font-semibold">
            Calculating real geographic distance matrix & seasonal weather forecasts...
          </div>
        ) : filteredRecs.length === 0 ? (
          <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs">
            No matches for this budget filter. Try switching to <strong>All Budgets</strong> or click any dot on the map above to plan directly.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredRecs.map((rec, idx) => {
              const tierInfo = TIER_STYLES[rec.budget_tier || 'BUDGET'] || TIER_STYLES.BUDGET;
              return (
                <div
                  key={rec.destination.id || idx}
                  onMouseEnter={() => setSelectedName(rec.destination.name)}
                  onMouseLeave={() => setSelectedName(null)}
                  className="glass-card glass-card-hover p-6 rounded-3xl border border-slate-200 space-y-4 flex flex-col justify-between shadow-sm"
                >
                  <div className="space-y-3">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="flex items-center flex-wrap gap-1.5">
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-cyan-100 text-cyan-800 border border-cyan-200">
                            {rec.destination.destination_type}
                          </span>
                          <span className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold border ${tierInfo.cls}`}>
                            {tierInfo.label}
                          </span>
                          {rec.fits_budget === true && (
                            <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-50 text-emerald-700 border border-emerald-200 inline-flex items-center gap-0.5">
                              <CheckCircle2 className="w-2.5 h-2.5" /> Fits Budget
                            </span>
                          )}
                          {rec.fits_budget === false && (
                            <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-50 text-amber-800 border border-amber-300 inline-flex items-center gap-0.5">
                              <AlertCircle className="w-2.5 h-2.5" /> Over Budget
                            </span>
                          )}
                        </div>
                        <h3 className="text-xl font-extrabold text-slate-900 mt-1">
                          {rec.destination.name}
                        </h3>
                        <span className="text-[11px] text-slate-500 font-semibold">
                          {rec.destination.state}, {rec.destination.country}
                        </span>
                      </div>

                      <div className="px-3 py-1 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 text-white font-extrabold text-xs shadow-sm whitespace-nowrap">
                        {rec.match_score}% Match
                      </div>
                    </div>

                    <p className="text-xs text-slate-600 leading-relaxed">
                      {rec.destination.description}
                    </p>

                    {rec.match_reasons && rec.match_reasons.length > 0 && (
                      <div className="flex flex-wrap gap-1">
                        {rec.match_reasons.slice(0, 2).map((reason, rIdx) => (
                          <span
                            key={rIdx}
                            className="text-[10px] font-semibold px-2 py-0.5 rounded-lg bg-cyan-50/70 text-cyan-900 border border-cyan-100"
                          >
                            {reason}
                          </span>
                        ))}
                      </div>
                    )}

                    <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 text-xs">
                      <div className="flex items-center justify-between gap-2 font-bold text-slate-800 text-[11px]">
                        <span className="flex items-center gap-1.5 text-cyan-800">
                          <Clock className="w-3.5 h-3.5 text-cyan-600 shrink-0" />
                          {rec.estimated_travel_time}
                        </span>
                        {rec.distance_km !== undefined && (
                          <span className="px-2 py-0.5 rounded bg-white text-slate-700 font-mono text-[10px] border border-slate-200 whitespace-nowrap">
                            {rec.distance_km} km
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

                    {rec.destination.places && rec.destination.places.length > 0 && (
                      <div className="pt-1 space-y-1.5">
                        <div className="text-[10px] font-extrabold text-slate-400 uppercase tracking-wider">
                          Curated Places Included:
                        </div>
                        <div className="space-y-1">
                          {rec.destination.places.slice(0, 3).map((place, pIdx) => (
                            <div key={pIdx} className="text-xs text-slate-700 flex items-center justify-between bg-white p-2 rounded-xl border border-slate-200">
                              <span className="font-bold text-[11px] text-slate-900 truncate max-w-[70%]">{place.name}</span>
                              <span className="text-[10px] font-extrabold text-cyan-700">₹{Math.round(place.estimated_cost)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  <div className="pt-4 border-t border-slate-200 flex items-center justify-between gap-2">
                    <div className="text-xs text-slate-600">
                      Est. Total: <strong className="text-cyan-800 font-extrabold text-sm">₹{Math.round(rec.estimated_total_cost || 0).toLocaleString()}</strong>
                      {rec.maps_directions_url && (
                        <a
                          href={rec.maps_directions_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="block text-[10px] font-bold text-indigo-600 hover:underline mt-0.5 inline-flex items-center gap-0.5"
                        >
                          Google Maps <ExternalLink className="w-2.5 h-2.5" />
                        </a>
                      )}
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
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
