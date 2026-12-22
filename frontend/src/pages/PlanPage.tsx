import React, { useState, useEffect, useMemo } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Calendar, Sparkles, RefreshCw, MapPin, Wallet, Navigation } from 'lucide-react';
import { api } from '../api/client';
import { Destination, BudgetCheckResult } from '../types';
import { BudgetCheckModal } from '../components/BudgetCheckModal';

const ORIGIN_OPTIONS = [
  // Tamil Nadu & Puducherry
  'Chennai', 'Coimbatore', 'Madurai', 'Trichy', 'Salem', 'Erode',
  'Tirunelveli', 'Vellore', 'Thanjavur', 'Kumbakonam', 'Kodaikanal',
  'Ooty', 'Coonoor', 'Yercaud', 'Valparai', 'Yelagiri', 'Mahabalipuram',
  'Kanchipuram', 'Pondicherry', 'Rameshwaram', 'Kanyakumari', 'Tiruppur',
  'Thoothukudi', 'Nagercoil', 'Dindigul', 'Karur', 'Hosur', 'Cuddalore',
  'Villupuram', 'Nagapattinam', 'Tenkasi', 'Pollachi', 'Tiruvannamalai',
  'Palani', 'Chidambaram', 'Karaikudi',
  // Major Indian Cities
  'Bangalore', 'Mumbai', 'Pune', 'Delhi', 'Hyderabad', 'Kolkata',
  'Kochi', 'Ahmedabad', 'Jaipur', 'Goa',
];

const BUDGET_PRESETS = [
  { label: 'Micro', value: 1500, desc: 'Bus / hostel / local eats' },
  { label: 'Budget', value: 5000, desc: 'AC bus or train / lodge' },
  { label: 'Mid-Range', value: 18000, desc: 'Boutique stay / curated dining' },
  { label: 'Luxury', value: 45000, desc: 'Flight / 5-star / fine dining' },
  { label: 'International', value: 75000, desc: 'Global flight / resort' },
];

export const PlanPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();

  const initialData = location.state?.tripData || {
    title: 'Kodaikanal Hills Weekend',
    origin: 'Coimbatore',
    destination: 'Kodaikanal',
    start_date: '2026-09-12',
    end_date: '2026-09-14',
    traveler_count: 2,
    budget: 12000,
    currency: 'INR',
    trip_type: 'DOMESTIC',
    primary_goal: 'Misty lakes, viewpoints, and peaceful cafes.'
  };

  const [formData, setFormData] = useState<any>(initialData);
  const [catalog, setCatalog] = useState<Destination[]>([]);
  const [regionFilter, setRegionFilter] = useState<string>('ALL');
  const [loading, setLoading] = useState(false);
  const [locating, setLocating] = useState(false);
  const [locationNote, setLocationNote] = useState<string>('');
  const [error, setError] = useState('');
  const [budgetCheck, setBudgetCheck] = useState<BudgetCheckResult | null>(null);
  const [isBudgetModalOpen, setIsBudgetModalOpen] = useState(false);

  useEffect(() => {
    api.getDestinations()
      .then((res) => {
        if (res.success && res.data) setCatalog(res.data);
      })
      .catch(() => {});
  }, []);

  const filteredDestinations = useMemo(() => {
    if (regionFilter === 'ALL') return catalog;
    return catalog.filter((d) => d.destination_type === regionFilter);
  }, [catalog, regionFilter]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev: any) => ({
      ...prev,
      [name]: name === 'traveler_count' || name === 'budget' ? Number(value) : value,
      ...(name === 'origin' ? { origin_lat: undefined, origin_lon: undefined } : {}),
    }));
    if (name === 'origin') setLocationNote('');
  };

  const handleUseCurrentLocation = () => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported in this browser.');
      return;
    }
    setLocating(true);
    setError('');
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { latitude, longitude } = pos.coords;
          const res = await api.resolveLocation({ latitude, longitude });
          if (res.success && res.data) {
            setFormData((prev: any) => ({
              ...prev,
              origin: res.data!.name,
              origin_lat: res.data!.latitude,
              origin_lon: res.data!.longitude,
            }));
            setLocationNote(`Detected: ${res.data.name}${res.data.state ? `, ${res.data.state}` : ''} (${res.data.provider.replace('_', ' ')})`);
          }
        } catch {
          setError('Could not resolve your live GPS coordinates. Please type your city manually.');
        } finally {
          setLocating(false);
        }
      },
      () => {
        setLocating(false);
        setError('Location access denied. Type any Tamil Nadu or Indian city directly (e.g., Madurai, Coimbatore, Trichy).');
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  };

  const handleQuickPick = (dest: Destination) => {
    const isIntl = dest.destination_type === 'INTERNATIONAL';
    const days = isIntl ? 4 : dest.destination_type === 'NEARBY' ? 1 : 3;
    const start = formData.start_date || '2026-09-12';
    const endObj = new Date(`${start}T00:00:00`);
    endObj.setDate(endObj.getDate() + Math.max(0, days - 1));
    const endDate = endObj.toISOString().slice(0, 10);
    const travelers = Math.max(1, Number(formData.traveler_count || 1));

    setFormData((prev: any) => ({
      ...prev,
      destination: dest.name,
      title: `${dest.name} ${days <= 1 ? 'Day Escape' : `${days}-Day Trip`}`,
      end_date: endDate,
      trip_type: isIntl ? 'INTERNATIONAL' : dest.destination_type === 'NEARBY' ? 'DAY_TRIP' : 'DOMESTIC',
      budget: Math.max(1000, Math.round(dest.average_cost * travelers)),
      primary_goal: dest.description || `Explore ${dest.name} within budget.`
    }));
  };

  const inferredTier = useMemo(() => {
    const s = new Date(`${formData.start_date}T00:00:00`);
    const e = new Date(`${formData.end_date}T00:00:00`);
    const days = Math.max(1, Math.round((e.getTime() - s.getTime()) / 86400000) + 1);
    const pppd = (Number(formData.budget) || 0) / Math.max(1, Number(formData.traveler_count) || 1) / days;
    if (pppd <= 1500) return { label: 'MICRO', cls: 'bg-emerald-100 text-emerald-800 border-emerald-200' };
    if (pppd <= 3500) return { label: 'BUDGET', cls: 'bg-sky-100 text-sky-800 border-sky-200' };
    if (pppd <= 8500) return { label: 'MID-RANGE', cls: 'bg-indigo-100 text-indigo-800 border-indigo-200' };
    return { label: 'LUXURY', cls: 'bg-amber-100 text-amber-800 border-amber-200' };
  }, [formData.budget, formData.traveler_count, formData.start_date, formData.end_date]);

  const executeCreateTrip = async (payload: any) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.createTrip(payload);
      if (res.success && res.data) {
        setIsBudgetModalOpen(false);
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      // Highest priority: check budget & number of people FIRST!
      const checkRes = await api.checkBudget({
        origin: formData.origin,
        destination: formData.destination,
        start_date: formData.start_date,
        end_date: formData.end_date,
        traveler_count: Number(formData.traveler_count),
        budget: Number(formData.budget),
        trip_type: formData.trip_type,
        origin_lat: formData.origin_lat,
        origin_lon: formData.origin_lon,
      });

      if (checkRes.success && checkRes.data && !checkRes.data.is_feasible) {
        setBudgetCheck(checkRes.data);
        setIsBudgetModalOpen(true);
        setLoading(false);
        return;
      }

      await executeCreateTrip(formData);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error checking budget & generating itinerary');
      setLoading(false);
    }
  };

  const handleAcceptReduceDays = async () => {
    if (!budgetCheck || !budgetCheck.suggested_end_date || !budgetCheck.suggested_days) return;
    const updated = {
      ...formData,
      end_date: budgetCheck.suggested_end_date,
      title: `${formData.destination} ${budgetCheck.suggested_days <= 1 ? 'Day Trip' : `${budgetCheck.suggested_days}-Day Trip`}`,
      trip_type: budgetCheck.suggested_days === 1 && formData.trip_type !== 'INTERNATIONAL' ? 'DAY_TRIP' : formData.trip_type,
    };
    setFormData(updated);
    await executeCreateTrip(updated);
  };

  const handleAcceptRaiseBudget = async () => {
    if (!budgetCheck) return;
    const updated = {
      ...formData,
      budget: budgetCheck.raised_budget,
    };
    setFormData(updated);
    await executeCreateTrip(updated);
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-8">
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-extrabold">
          <Calendar className="w-3.5 h-3.5 text-cyan-600" />
          <span>Mode 2 — Budget-First, Location-Aware Itinerary Planner</span>
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900">
          Configure Your Journey
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
          Budget and group size come first. If your budget is too tight for the selected destination, days, and members, we will suggest reducing days or raising your budget before creating the trip.
        </p>
      </div>

      {/* Quick Destination Catalog Picker */}
      {catalog.length > 0 && (
        <div className="glass-card p-6 rounded-3xl border border-slate-200 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <h2 className="text-xs font-extrabold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
              <MapPin className="w-4 h-4 text-cyan-600" />
              <span>Quick-Pick a Destination ({filteredDestinations.length})</span>
            </h2>
            <div className="flex flex-wrap gap-1.5 text-[11px] font-bold">
              {['ALL', 'NEARBY', 'DOMESTIC', 'INTERNATIONAL'].map((type) => (
                <button
                  key={type}
                  type="button"
                  onClick={() => setRegionFilter(type)}
                  className={`px-3 py-1 rounded-full border transition-colors ${
                    regionFilter === type
                      ? 'bg-slate-900 text-white border-slate-900'
                      : 'bg-white text-slate-600 border-slate-200 hover:border-cyan-400'
                  }`}
                >
                  {type === 'ALL' ? 'All Places' : type.charAt(0) + type.slice(1).toLowerCase()}
                </button>
              ))}
            </div>
          </div>

          <div className="flex flex-wrap gap-2 max-h-44 overflow-y-auto pr-1">
            {filteredDestinations.map((dest) => {
              const active = formData.destination?.toLowerCase() === dest.name.toLowerCase();
              return (
                <button
                  key={dest.id}
                  type="button"
                  onClick={() => handleQuickPick(dest)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-bold border transition-all flex items-center gap-2 ${
                    active
                      ? 'bg-gradient-to-r from-cyan-600 to-indigo-600 text-white border-transparent shadow-sm'
                      : 'bg-slate-50 hover:bg-cyan-50 text-slate-800 border-slate-200 hover:border-cyan-300'
                  }`}
                >
                  <span>{dest.name}</span>
                  <span className={`text-[10px] font-mono ${active ? 'text-cyan-100' : 'text-slate-500'}`}>
                    ₹{Math.round(dest.average_cost).toLocaleString()}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Main Configuration Form */}
      <div className="glass-card p-8 rounded-3xl border border-slate-200 space-y-6">
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Budget Preset Bar */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                <Wallet className="w-4 h-4 text-cyan-600" />
                Budget Tier Presets (Priority #1)
              </span>
              <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-extrabold border ${inferredTier.cls}`}>
                Auto Plan Tier: {inferredTier.label}
              </span>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
              {BUDGET_PRESETS.map((bp) => (
                <button
                  key={bp.label}
                  type="button"
                  onClick={() => setFormData((prev: any) => ({ ...prev, budget: bp.value }))}
                  className={`p-2.5 rounded-xl border text-left transition-all ${
                    Number(formData.budget) === bp.value
                      ? 'bg-cyan-50 border-cyan-500 shadow-sm'
                      : 'bg-slate-50 border-slate-200 hover:border-cyan-300'
                  }`}
                >
                  <div className="text-xs font-extrabold text-slate-900">{bp.label}</div>
                  <div className="text-[11px] font-mono font-bold text-cyan-700">₹{bp.value.toLocaleString()}</div>
                  <div className="text-[10px] text-slate-500 leading-tight mt-0.5">{bp.desc}</div>
                </button>
              ))}
            </div>
          </div>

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
              <div className="flex items-center justify-between mb-1">
                <label className="block text-xs font-bold text-slate-700">Starting Location (Any TN / India City)</label>
                <button
                  type="button"
                  onClick={handleUseCurrentLocation}
                  disabled={locating}
                  className="text-[10px] font-extrabold text-cyan-700 hover:text-cyan-900 inline-flex items-center gap-1"
                >
                  <Navigation className={`w-3 h-3 ${locating ? 'animate-pulse' : ''}`} />
                  {locating ? 'Detecting...' : 'Use Live GPS'}
                </button>
              </div>
              <input
                type="text"
                name="origin"
                list="origin-cities"
                value={formData.origin}
                onChange={handleChange}
                placeholder="e.g., Madurai, Coimbatore, Trichy, Salem..."
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
              {locationNote && (
                <div className="text-[10px] font-semibold text-emerald-700 mt-1">{locationNote}</div>
              )}
              <datalist id="origin-cities">
                {ORIGIN_OPTIONS.map((c) => <option key={c} value={c} />)}
              </datalist>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Destination City</label>
              <input
                type="text"
                name="destination"
                list="dest-cities"
                value={formData.destination}
                onChange={handleChange}
                required
                className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
              <datalist id="dest-cities">
                {catalog.map((d) => <option key={d.id} value={d.name} />)}
              </datalist>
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
              <label className="block text-xs font-bold text-slate-700 mb-1">Total Budget (INR ₹) — Priority #1</label>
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

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Travelers (Priority #1)</label>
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
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Trip Type</label>
                <select
                  name="trip_type"
                  value={formData.trip_type}
                  onChange={handleChange}
                  className="w-full bg-slate-50 text-slate-900 text-xs px-3 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
                >
                  <option value="MICRO_TRIP">Micro Trip</option>
                  <option value="DAY_TRIP">Day Trip</option>
                  <option value="DOMESTIC">Domestic</option>
                  <option value="INTERNATIONAL">International</option>
                </select>
              </div>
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
                <span>Checking Budget, Location &amp; Building Itinerary...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5 text-white" />
                <span>Check Budget &amp; Generate Itinerary for {formData.destination || 'Trip'}</span>
              </>
            )}
          </button>
        </form>
      </div>

      {budgetCheck && (
        <BudgetCheckModal
          result={budgetCheck}
          isOpen={isBudgetModalOpen}
          onClose={() => setIsBudgetModalOpen(false)}
          onReduceDays={handleAcceptReduceDays}
          onRaiseBudget={handleAcceptRaiseBudget}
          isSubmitting={loading}
        />
      )}
    </div>
  );
};
