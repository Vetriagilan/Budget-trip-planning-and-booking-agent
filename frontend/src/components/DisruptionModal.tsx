import React from 'react';
import { AlertTriangle, ArrowRight, CheckCircle2, ShieldAlert, DollarSign, Clock, RefreshCw, X } from 'lucide-react';
import { DisruptionCase, RecoveryPlan } from '../types';

interface DisruptionModalProps {
  disruption: DisruptionCase;
  isOpen: boolean;
  onClose: () => void;
  onApprove: (planId: string) => void;
  isApplying?: boolean;
}

export const DisruptionModal: React.FC<DisruptionModalProps> = ({
  disruption,
  isOpen,
  onClose,
  onApprove,
  isApplying = false
}) => {
  if (!isOpen || !disruption) return null;

  const plan: RecoveryPlan | undefined = disruption.recovery_plans?.[0];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-md animate-fadeIn">
      <div className="relative w-full max-w-3xl glass-card bg-white border border-rose-300 rounded-3xl shadow-2xl overflow-hidden text-slate-900">
        
        {/* Top Header Banner */}
        <div className="bg-gradient-to-r from-rose-500 via-red-600 to-amber-600 p-5 text-white flex items-start justify-between">
          <div className="flex items-start gap-3">
            <div className="p-3 bg-white/20 rounded-2xl backdrop-blur-sm border border-white/30 text-white">
              <AlertTriangle className="w-7 h-7 animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase bg-white/20 border border-white/30 text-white">
                  {disruption.severity} SEVERITY DISRUPTION
                </span>
                <span className="text-xs text-rose-100 font-semibold">Automated Monitoring Alert</span>
              </div>
              <h2 className="text-xl font-extrabold text-white mt-1">
                Travel Disruption Detected & Analyzed
              </h2>
              <p className="text-xs text-rose-100 mt-1 max-w-xl leading-relaxed">
                {disruption.impact_summary}
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1 text-white/80 hover:text-white rounded-lg hover:bg-white/10 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 space-y-6 max-h-[75vh] overflow-y-auto">
          
          {/* Autonomous AI Recovery Summary */}
          {plan && (
            <div className="p-4 rounded-2xl bg-cyan-50 border border-cyan-200">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2 text-cyan-900 text-xs font-extrabold uppercase tracking-wider">
                  <ShieldAlert className="w-4 h-4 text-cyan-700" />
                  <span>Autonomous Recovery Proposal</span>
                </div>
                <div className="flex items-center gap-3 text-xs">
                  <span className="text-slate-600 font-medium">Retention Score:</span>
                  <span className="font-extrabold text-emerald-700">
                    {Math.round((plan.goal_score || 0.94) * 100)}%
                  </span>
                  <span className="text-slate-600 font-medium">Budget Impact:</span>
                  <span className="font-extrabold text-cyan-800">
                    +{plan.estimated_cost_change >= 0 ? `₹${plan.estimated_cost_change}` : `-₹${Math.abs(plan.estimated_cost_change)}`}
                  </span>
                </div>
              </div>
              <p className="text-xs text-slate-700 leading-relaxed font-medium">
                {plan.summary}
              </p>
            </div>
          )}

          {/* Action List */}
          {plan && plan.actions && (
            <div className="space-y-3">
              <h3 className="text-xs font-extrabold text-slate-800 uppercase tracking-wider">
                Proposed Remediation Actions ({plan.actions.length})
              </h3>

              <div className="space-y-2.5">
                {plan.actions.map((action, idx) => (
                  <div
                    key={action.id || idx}
                    className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex items-start justify-between gap-4 text-xs shadow-sm"
                  >
                    <div className="flex items-start gap-3">
                      <div className="w-6 h-6 rounded-full bg-slate-200 text-slate-800 font-bold flex items-center justify-center text-[10px] mt-0.5">
                        {idx + 1}
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-slate-900">{action.action_type.replace('_', ' ')}</span>
                          <span
                            className={`px-2 py-0.5 rounded-full text-[9px] font-extrabold uppercase ${
                              action.risk_level === 'HIGH'
                                ? 'bg-rose-100 text-rose-800 border border-rose-200'
                                : action.risk_level === 'MEDIUM'
                                ? 'bg-amber-100 text-amber-800 border border-amber-200'
                                : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                            }`}
                          >
                            {action.risk_level} RISK
                          </span>
                          {action.requires_confirmation && (
                            <span className="text-[10px] text-amber-700 font-bold italic">
                              Requires Approval
                            </span>
                          )}
                        </div>
                        <p className="text-slate-600 mt-1 leading-snug">
                          {action.reason}
                        </p>
                        {action.new_value && (
                          <div className="text-[11px] text-cyan-800 mt-1.5 font-mono bg-cyan-100/70 px-2.5 py-1 rounded-lg inline-block border border-cyan-200 font-semibold">
                            {JSON.stringify(action.new_value).replace(/[{}"\\]/g, ' ')}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>

        {/* Footer Actions */}
        <div className="p-4 bg-slate-50 border-t border-slate-200 flex items-center justify-between">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:text-slate-900 transition-colors"
          >
            Review Later
          </button>

          {plan && (
            <button
              onClick={() => onApprove(plan.id)}
              disabled={isApplying}
              className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 via-teal-600 to-cyan-600 hover:opacity-95 text-white font-extrabold text-xs shadow-md shadow-emerald-600/20 transition-all active:scale-95 disabled:opacity-50"
            >
              {isApplying ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Upgrading to Itinerary V2...</span>
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Approve & Update Itinerary (Version 2)</span>
                </>
              )}
            </button>
          )}
        </div>

      </div>
    </div>
  );
};
