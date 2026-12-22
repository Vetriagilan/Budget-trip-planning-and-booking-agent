import React from 'react';
import { Cpu, CheckCircle2, Clock, Terminal, ChevronRight, X } from 'lucide-react';
import { AgentRun } from '../types';

interface AgentObservabilityDrawerProps {
  runs: AgentRun[];
  isOpen: boolean;
  onClose: () => void;
}

export const AgentObservabilityDrawer: React.FC<AgentObservabilityDrawerProps> = ({ runs, isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-y-0 right-0 z-50 w-full max-w-lg bg-white/95 backdrop-blur-xl border-l border-slate-200 shadow-2xl flex flex-col text-slate-900 animate-slideLeft">
      
      {/* Header */}
      <div className="p-5 border-b border-slate-200 flex items-center justify-between bg-slate-50">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-cyan-100 rounded-2xl border border-cyan-200 text-cyan-700">
            <Cpu className="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <h3 className="font-extrabold text-base text-slate-900">Agent Execution Observability</h3>
            <p className="text-xs text-slate-500 font-medium">Real-time state & decision telemetry</p>
          </div>
        </div>

        <button
          onClick={onClose}
          className="p-1 text-slate-400 hover:text-slate-900 rounded-lg hover:bg-slate-200 transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Log Items */}
      <div className="flex-1 p-5 overflow-y-auto space-y-4">
        {runs.length === 0 ? (
          <div className="p-8 text-center text-slate-500 text-xs">
            No agent executions logged yet. Execute a plan or simulate a disruption to inspect agent state runs.
          </div>
        ) : (
          runs.map((run, idx) => (
            <div
              key={run.id || idx}
              className="glass-card p-4 rounded-2xl space-y-2 border border-slate-200 hover:border-cyan-400 transition-colors shadow-sm"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-500" />
                  <span className="font-extrabold text-xs text-cyan-800">{run.agent_name}</span>
                </div>
                <div className="flex items-center gap-2 text-[10px] text-slate-500 font-mono font-bold">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3 text-cyan-600" />
                    {run.latency_ms}ms
                  </span>
                  <span className="px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 font-bold border border-slate-200">
                    {run.run_id}
                  </span>
                </div>
              </div>

              <div className="bg-slate-50 p-3 rounded-xl border border-slate-200 font-mono text-[11px] text-slate-800 space-y-1.5 overflow-x-auto">
                <div className="text-slate-400 text-[10px] uppercase font-bold">Input Summary:</div>
                <div className="text-cyan-900 font-semibold">{JSON.stringify(run.input_summary)}</div>

                <div className="text-slate-400 text-[10px] uppercase font-bold mt-1.5">Output State:</div>
                <div className="text-emerald-900 font-semibold">{JSON.stringify(run.output_summary)}</div>
              </div>
            </div>
          ))
        )}
      </div>

    </div>
  );
};
