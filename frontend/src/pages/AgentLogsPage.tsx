import React, { useEffect, useState } from 'react';
import { Cpu, Clock, CheckCircle2, RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { AgentRun } from '../types';

export const AgentLogsPage: React.FC = () => {
  const [runs, setRuns] = useState<AgentRun[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLogs();
  }, []);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const res = await api.getAgentRuns();
      if (res.success && res.data) {
        setRuns(res.data);
      }
    } catch (err) {
      console.error('Error fetching agent runs:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      
      <div className="flex items-center justify-between">
        <div>
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-cyan-100 border border-cyan-200 text-cyan-800 text-[11px] font-extrabold mb-2">
            <Cpu className="w-3.5 h-3.5 text-cyan-600" />
            <span>Autonomous Intelligence Telemetry</span>
          </div>
          <h1 className="text-3xl font-extrabold text-slate-900">
            Agent Execution & Observability Log
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 mt-1">
            Audit trailing log of state transformations, goal parsing, destination rankings, and disruption recovery decisions.
          </p>
        </div>

        <button
          onClick={fetchLogs}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-cyan-800 border border-slate-300 text-xs font-bold transition-colors shadow-sm"
        >
          <RefreshCw className="w-4 h-4 text-cyan-600" />
          <span>Refresh Telemetry</span>
        </button>
      </div>

      {loading ? (
        <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs font-semibold">
          Fetching live agent execution logs...
        </div>
      ) : runs.length === 0 ? (
        <div className="p-12 text-center glass-card rounded-2xl text-slate-500 text-xs">
          No agent runs logged yet. Execute a trip goal or trigger a disruption simulation to view agent telemetry.
        </div>
      ) : (
        <div className="space-y-4">
          {runs.map((run, idx) => (
            <div
              key={run.id || idx}
              className="glass-card p-5 rounded-3xl border border-slate-200 space-y-3 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-2xl bg-cyan-100 border border-cyan-200 text-cyan-800 flex items-center justify-center font-extrabold text-xs">
                    {idx + 1}
                  </div>
                  <div>
                    <h3 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
                      <span>{run.agent_name}</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] bg-emerald-100 text-emerald-800 font-mono font-bold">
                        {run.status}
                      </span>
                    </h3>
                    <span className="text-[10px] text-slate-500 font-mono font-medium">Run ID: {run.run_id}</span>
                  </div>
                </div>

                <div className="flex items-center gap-4 text-xs font-mono font-bold text-slate-600">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5 text-cyan-600" />
                    Latency: {run.latency_ms}ms
                  </span>
                  <span>{new Date(run.created_at).toLocaleTimeString()}</span>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
                <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-200 font-mono text-xs text-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase font-bold block">Input Summary</span>
                  <div className="text-cyan-900 font-semibold break-words">{JSON.stringify(run.input_summary, null, 2)}</div>
                </div>

                <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-200 font-mono text-xs text-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase font-bold block">Output State</span>
                  <div className="text-emerald-900 font-semibold break-words">{JSON.stringify(run.output_summary, null, 2)}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

    </div>
  );
};
