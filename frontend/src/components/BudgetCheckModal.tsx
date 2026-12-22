import React from 'react';
import { AlertTriangle, Calendar, TrendingUp, Users, MapPin, X, CheckCircle2 } from 'lucide-react';
import { BudgetCheckResult } from '../types';

interface BudgetCheckModalProps {
  result: BudgetCheckResult;
  isOpen: boolean;
  onClose: () => void;
  onReduceDays: () => void;
  onRaiseBudget: () => void;
  isSubmitting?: boolean;
}

export const BudgetCheckModal: React.FC<BudgetCheckModalProps> = ({
  result,
  isOpen,
  onClose,
  onReduceDays,
  onRaiseBudget,
  isSubmitting = false,
}) => {
  if (!isOpen || !result) return null;

  const hasSuggestedDays = typeof result.suggested_days === 'number' && result.suggested_days >= 1;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-md">
      <div className="relative w-full max-w-xl bg-white border border-amber-300 rounded-3xl shadow-2xl overflow-hidden text-slate-900">
        {/* Header */}
        <div className="bg-gradient-to-r from-amber-500 via-orange-500 to-rose-500 p-5 text-white flex items-start justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="p-2.5 bg-white/20 rounded-2xl border border-white/30">
              <AlertTriangle className="w-6 h-6" />
            </div>
            <div>
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase bg-white/20 border border-white/30">
                Budget Priority Alert
              </span>
              <h2 className="text-lg font-extrabold mt-1">
                Budget Insufficient for Selected Plan
              </h2>
              <p className="text-xs text-amber-50 mt-0.5">
                {result.origin} → {result.destination} · {result.requested_days} day{result.requested_days > 1 ? 's' : ''} · {result.traveler_count} traveler{result.traveler_count > 1 ? 's' : ''}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 text-white/80 hover:text-white rounded-lg hover:bg-white/10"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5">
          <p className="text-sm text-slate-700 leading-relaxed font-medium">
            {result.message}
          </p>

          {/* Metrics Grid */}
          <div className="grid grid-cols-3 gap-3 text-center">
            <div className="p-3 rounded-2xl bg-slate-50 border border-slate-200">
              <div className="text-[10px] uppercase font-bold text-slate-500">Your Budget</div>
              <div className="text-base font-extrabold text-slate-900 mt-0.5">
                ₹{Math.round(result.user_budget).toLocaleString()}
              </div>
            </div>
            <div className="p-3 rounded-2xl bg-rose-50 border border-rose-200">
              <div className="text-[10px] uppercase font-bold text-rose-600">Minimum Est.</div>
              <div className="text-base font-extrabold text-rose-700 mt-0.5">
                ₹{Math.round(result.estimated_cost).toLocaleString()}
              </div>
            </div>
            <div className="p-3 rounded-2xl bg-amber-50 border border-amber-200">
              <div className="text-[10px] uppercase font-bold text-amber-700">Shortfall</div>
              <div className="text-base font-extrabold text-amber-800 mt-0.5">
                ₹{Math.round(result.budget_shortfall).toLocaleString()}
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-600 bg-slate-50 px-3.5 py-2.5 rounded-xl border border-slate-200">
            <span className="inline-flex items-center gap-1 font-semibold">
              <MapPin className="w-3.5 h-3.5 text-cyan-600" />
              {result.distance_km} km (~{Math.max(0.5, Math.round((result.duration_minutes / 60) * 10) / 10)} hrs travel)
            </span>
            <span className="inline-flex items-center gap-1 font-semibold">
              <Users className="w-3.5 h-3.5 text-indigo-600" />
              {result.traveler_count} traveler{result.traveler_count > 1 ? 's' : ''}
            </span>
            <span className="ml-auto text-[10px] uppercase font-bold text-slate-400">
              via {result.route_provider.replace('_', ' ')}
            </span>
          </div>

          {/* Choice Cards */}
          <div className="space-y-2.5">
            {hasSuggestedDays && (
              <button
                type="button"
                disabled={isSubmitting}
                onClick={onReduceDays}
                className="w-full p-4 rounded-2xl bg-emerald-50 hover:bg-emerald-100 border-2 border-emerald-400 text-left transition-all flex items-center justify-between gap-3 disabled:opacity-50"
              >
                <div className="flex items-start gap-3">
                  <Calendar className="w-5 h-5 text-emerald-700 mt-0.5 shrink-0" />
                  <div>
                    <div className="text-xs font-extrabold text-emerald-900">
                      OK — Reduce trip to {result.suggested_days} day{result.suggested_days! > 1 ? 's' : ''} (Keep ₹{Math.round(result.user_budget).toLocaleString()} budget)
                    </div>
                    <div className="text-[11px] text-emerald-700 mt-0.5">
                      New end date: <strong>{result.suggested_end_date}</strong> · Est. cost ₹{Math.round(result.suggested_days_cost || 0).toLocaleString()} for {result.traveler_count} traveler{result.traveler_count > 1 ? 's' : ''}.
                    </div>
                  </div>
                </div>
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
              </button>
            )}

            <button
              type="button"
              disabled={isSubmitting}
              onClick={onRaiseBudget}
              className="w-full p-4 rounded-2xl bg-indigo-50 hover:bg-indigo-100 border-2 border-indigo-400 text-left transition-all flex items-center justify-between gap-3 disabled:opacity-50"
            >
              <div className="flex items-start gap-3">
                <TrendingUp className="w-5 h-5 text-indigo-700 mt-0.5 shrink-0" />
                <div>
                  <div className="text-xs font-extrabold text-indigo-900">
                    Raise budget to ₹{Math.round(result.raised_budget).toLocaleString()} (Keep all {result.requested_days} day{result.requested_days > 1 ? 's' : ''})
                  </div>
                  <div className="text-[11px] text-indigo-700 mt-0.5">
                    Covers {result.destination} for {result.requested_days} day{result.requested_days > 1 ? 's' : ''} &amp; {result.traveler_count} member{result.traveler_count > 1 ? 's' : ''} comfortably.
                  </div>
                </div>
              </div>
              <CheckCircle2 className="w-5 h-5 text-indigo-600 shrink-0" />
            </button>
          </div>
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 bg-slate-50 border-t border-slate-200 flex items-center justify-end">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:text-slate-900"
          >
            Cancel &amp; Edit Manually
          </button>
        </div>
      </div>
    </div>
  );
};
