import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, Clock, Zap, Cpu } from 'lucide-react';
import { api } from '../api/client';
import { Trip, DisruptionCase, AgentRun } from '../types';
import { TimelineView } from '../components/TimelineView';
import { DependencyGraphView } from '../components/DependencyGraphView';
import { ItineraryMap } from '../components/ItineraryMap';
import { DisruptionModal } from '../components/DisruptionModal';
import { AgentObservabilityDrawer } from '../components/AgentObservabilityDrawer';
import { DemoBar } from '../components/DemoBar';

export const ManagePage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const tripIdParam = searchParams.get('tripId');

  const [allTrips, setAllTrips] = useState<Trip[]>([]);
  const [trip, setTrip] = useState<Trip | null>(null);
  const [loading, setLoading] = useState(true);
  const [disruption, setDisruption] = useState<DisruptionCase | null>(null);
  const [isDisruptionModalOpen, setIsDisruptionModalOpen] = useState(false);
  const [isSimulating, setIsSimulating] = useState(false);
  const [isApplyingRecovery, setIsApplyingRecovery] = useState(false);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [agentRuns, setAgentRuns] = useState<AgentRun[]>([]);

  useEffect(() => {
    fetchTripData();
    fetchAgentRuns();
  }, [tripIdParam]);

  const fetchTripData = async () => {
    try {
      const res = await api.getUserTrips();
      if (res.success && res.data && res.data.length > 0) {
        setAllTrips(res.data);
        let targetTrip = res.data.find((t) => t.id === tripIdParam);
        if (!targetTrip) {
          targetTrip = res.data.find((t) => t.destination === 'Delhi') || res.data[0];
        }
        setTrip(targetTrip);
      }
    } catch (err) {
      console.error('Error fetching trip details:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchAgentRuns = async () => {
    try {
      const res = await api.getAgentRuns();
      if (res.success && res.data) {
        setAgentRuns(res.data);
      }
    } catch (err) {
      console.error('Error fetching agent runs:', err);
    }
  };

  const primaryItem = trip?.active_itinerary?.items?.[0];
  const primaryType = primaryItem?.item_type?.toUpperCase() || 'FLIGHT';

  const handleSimulateDisruption = async () => {
    if (!trip) return;
    setIsSimulating(true);
    const eventType = primaryType === 'BUS' ? 'TRAFFIC_DELAY' : primaryType === 'TRAIN' ? 'TRAIN_DELAY' : 'FLIGHT_DELAY';
    const label = primaryType === 'BUS' ? 'Bus / Traffic' : primaryType === 'TRAIN' ? 'Train' : 'Flight';
    try {
      const res = await api.simulateDisruption(trip.id, {
        event_type: eventType,
        delay_hours: 5,
        title: `5-Hour ${label} Delay Detected (${primaryItem?.external_reference || trip.destination})`,
        description: `Primary segment "${primaryItem?.title || trip.title}" delayed by 5 hours.`
      });

      if (res.success && res.data) {
        setDisruption(res.data);
        setIsDisruptionModalOpen(true);
        fetchTripData();
        fetchAgentRuns();
      }
    } catch (err) {
      console.error('Error simulating disruption:', err);
    } finally {
      setIsSimulating(false);
    }
  };

  const handleApproveRecovery = async (planId: string) => {
    setIsApplyingRecovery(true);
    try {
      const res = await api.approveRecoveryPlan(planId);
      if (res.success && res.data) {
        setTrip(res.data);
        setAllTrips((prev) => prev.map((t) => (t.id === res.data!.id ? res.data! : t)));
        setIsDisruptionModalOpen(false);
        fetchAgentRuns();
      }
    } catch (err) {
      console.error('Error approving recovery plan:', err);
    } finally {
      setIsApplyingRecovery(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center text-slate-500 text-xs font-semibold">
        Loading Autonomous Travel Management Engine...
      </div>
    );
  }

  if (!trip) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center text-slate-500 text-xs space-y-3">
        <div>No active trip found. Please plan or load a sample trip first.</div>
      </div>
    );
  }

  const activeItinerary = trip.active_itinerary;
  const isRecovered = trip.status === 'RECOVERED';
  const isDisrupted = trip.status === 'DISRUPTED';
  const delayLabel = primaryType === 'BUS' ? 'Traffic/Bus Delay' : primaryType === 'TRAIN' ? 'Train Delay' : 'Flight Delay';

  return (
    <div className="space-y-6 pb-16">
      <DemoBar
        onSimulateDisruption={handleSimulateDisruption}
        onLoadDayTrip={() => {
          const pondy = allTrips.find((t) => t.destination === 'Pondicherry');
          if (pondy) {
            setTrip(pondy);
            setSearchParams({ tripId: pondy.id });
          }
        }}
        onLoadFlightTrip={() => {
          const delhi = allTrips.find((t) => t.destination === 'Delhi');
          if (delhi) {
            setTrip(delhi);
            setSearchParams({ tripId: delhi.id });
          }
        }}
        isSimulating={isSimulating}
      />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {isDisrupted && (
          <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 flex items-center justify-between gap-4 shadow-sm">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-6 h-6 text-rose-600 animate-pulse" />
              <div>
                <div className="font-extrabold text-sm text-rose-900">Trip Status: DISRUPTED</div>
                <div className="text-xs text-rose-700">Primary transport delay detected. Autonomous recovery proposal pending review.</div>
              </div>
            </div>
            {disruption && (
              <button
                onClick={() => setIsDisruptionModalOpen(true)}
                className="px-4 py-2 rounded-xl bg-rose-600 text-white font-extrabold text-xs shadow-md hover:bg-rose-700 transition-colors"
              >
                Review Recovery Proposal
              </button>
            )}
          </div>
        )}

        {isRecovered && (
          <div className="p-4 rounded-2xl bg-indigo-50 border border-indigo-200 flex items-center justify-between gap-4 shadow-sm">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="w-6 h-6 text-indigo-600" />
              <div>
                <div className="font-extrabold text-sm text-indigo-900">Trip Recovered Successfully!</div>
                <div className="text-xs text-indigo-700">
                  Upgraded to <strong>Itinerary Version {activeItinerary?.version || 2}</strong>. Dependencies re-synchronized dynamically.
                </div>
              </div>
            </div>
            <span className="px-3.5 py-1 rounded-xl bg-indigo-600 text-white font-extrabold text-xs shadow-sm">
              ACTIVE VERSION {activeItinerary?.version}
            </span>
          </div>
        )}

        {/* Trip Summary Card with Trip Switcher */}
        <div className="glass-card p-6 sm:p-8 rounded-3xl border border-slate-200 space-y-6 shadow-sm">
          <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div>
              <div className="flex items-center flex-wrap gap-2">
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-cyan-100 text-cyan-800 border border-cyan-200">
                  MODE 3 — LIVE TRIP MANAGEMENT
                </span>
                <span className="text-xs text-slate-500 font-semibold">
                  Itinerary Version {activeItinerary?.version || 1}
                </span>
                <span className="text-xs text-slate-500 font-semibold">
                  · {trip.origin} → {trip.destination}
                </span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-1">
                {trip.title}
              </h1>
              <p className="text-xs text-slate-600 mt-1">
                Goal: <span className="text-slate-800 italic font-medium">"{trip.primary_goal}"</span>
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {allTrips.length > 1 && (
                <select
                  value={trip.id}
                  onChange={(e) => {
                    const next = allTrips.find((t) => t.id === e.target.value);
                    if (next) {
                      setTrip(next);
                      setSearchParams({ tripId: next.id });
                    }
                  }}
                  className="px-3 py-2 rounded-xl bg-slate-50 border border-slate-300 text-xs font-bold text-slate-800 focus:outline-none focus:border-cyan-600"
                >
                  {allTrips.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.title} ({t.destination})
                    </option>
                  ))}
                </select>
              )}

              <button
                onClick={() => setIsDrawerOpen(true)}
                className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-white hover:bg-slate-50 text-cyan-800 border border-slate-300 text-xs font-bold transition-colors shadow-sm"
              >
                <Cpu className="w-4 h-4 text-cyan-600" />
                <span>Inspect Agent Telemetry</span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 border-t border-slate-200 text-xs">
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Target Budget</span>
              <span className="text-slate-900 font-extrabold text-base">₹{trip.budget?.toLocaleString()}</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Est. Total Cost</span>
              <span className={`font-extrabold text-base ${(activeItinerary?.total_estimated_cost || 0) <= trip.budget ? 'text-emerald-700' : 'text-amber-700'}`}>
                ₹{activeItinerary?.total_estimated_cost?.toLocaleString()}
              </span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Dates & Travelers</span>
              <span className="text-slate-800 font-bold">{trip.start_date} · {trip.traveler_count} pax</span>
            </div>
            <div>
              <span className="text-slate-400 block text-[10px] uppercase font-bold">Generated By</span>
              <span className="text-slate-800 font-bold">{activeItinerary?.generated_by || 'Planner Agent'}</span>
            </div>
          </div>
        </div>

        {/* Live Itinerary Route Map */}
        <ItineraryMap
          items={activeItinerary?.items || []}
          origin={trip.origin}
          destination={trip.destination}
        />

        {/* Main Content Grid: Timeline & Dependency Graph */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Clock className="w-4 h-4 text-cyan-600" />
                <span>Chronological Itinerary Schedule</span>
              </h2>
              <span className="text-xs text-slate-500 font-mono font-semibold">
                {activeItinerary?.items.length || 0} Scheduled Components
              </span>
            </div>

            <TimelineView items={activeItinerary?.items || []} />
          </div>

          <div className="space-y-6">
            <DependencyGraphView dependencies={trip.dependencies || []} items={activeItinerary?.items || []} />

            <div className="glass-card p-5 rounded-2xl border border-slate-200 space-y-3">
              <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                <Zap className="w-4 h-4 text-amber-500" />
                <span>Disruption Simulation Engine</span>
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Test how the autonomous agent engine detects a 5-hour {delayLabel.toLowerCase()} on <strong>{trip.destination}</strong>, propagates downstream dependencies, and generates a Version 2 recovery plan.
              </p>
              <button
                onClick={handleSimulateDisruption}
                disabled={isSimulating}
                className="w-full py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-rose-600 hover:from-amber-600 hover:to-rose-700 text-white font-extrabold text-xs shadow-md transition-all active:scale-95 disabled:opacity-50"
              >
                {isSimulating ? 'Analyzing Disruption...' : `⚡ Trigger 5-Hour ${delayLabel}`}
              </button>
            </div>
          </div>
        </div>
      </div>

      {disruption && (
        <DisruptionModal
          disruption={disruption}
          isOpen={isDisruptionModalOpen}
          onClose={() => setIsDisruptionModalOpen(false)}
          onApprove={handleApproveRecovery}
          isApplying={isApplyingRecovery}
        />
      )}

      <AgentObservabilityDrawer
        runs={agentRuns}
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
      />
    </div>
  );
};
