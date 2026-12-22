import React from 'react';
import { Zap, MapPin, Plane, AlertTriangle, Cpu } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface DemoBarProps {
  onSimulateDisruption?: () => void;
  onLoadDayTrip?: () => void;
  onLoadFlightTrip?: () => void;
  isSimulating?: boolean;
}

export const DemoBar: React.FC<DemoBarProps> = ({
  onSimulateDisruption,
  onLoadDayTrip,
  onLoadFlightTrip,
  isSimulating = false
}) => {
  const navigate = useNavigate();

  return (
    <div className="bg-gradient-to-r from-indigo-50 via-sky-50 to-indigo-50 border-b border-indigo-200/80 py-2 px-4 shadow-sm">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3 text-xs">
        
        {/* Left Badge */}
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-0.5 rounded-full bg-indigo-600 text-white font-extrabold uppercase tracking-wider text-[10px] flex items-center gap-1 shadow-sm">
            <Zap className="w-3 h-3 text-amber-300 fill-amber-300 animate-pulse" />
            Hackathon Demo Mode
          </span>
          <span className="text-slate-700 font-medium text-[11px] hidden sm:inline">
            Test autonomous decision engine & disruption recovery in real-time
          </span>
        </div>

        {/* Action Controls */}
        <div className="flex items-center flex-wrap gap-2">
          <button
            onClick={onLoadDayTrip}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 text-[11px] font-semibold shadow-sm transition-colors"
            title="Load Pondicherry Day Trip (₹3,000 budget)"
          >
            <MapPin className="w-3.5 h-3.5 text-emerald-600" />
            <span>Load Day Trip (Pondicherry)</span>
          </button>

          <button
            onClick={onLoadFlightTrip}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 text-[11px] font-semibold shadow-sm transition-colors"
            title="Load Delhi Flight Trip (₹25,000 budget)"
          >
            <Plane className="w-3.5 h-3.5 text-sky-600" />
            <span>Load Flight Trip (Delhi)</span>
          </button>

          {onSimulateDisruption && (
            <button
              onClick={onSimulateDisruption}
              disabled={isSimulating}
              className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-amber-500 to-rose-600 hover:from-amber-600 hover:to-rose-700 text-white font-extrabold text-[11px] shadow-sm shadow-rose-500/20 transition-all active:scale-95 disabled:opacity-50"
            >
              <AlertTriangle className="w-3.5 h-3.5 animate-bounce" />
              <span>{isSimulating ? 'Analyzing Disruption...' : 'Simulate 5h Flight Delay'}</span>
            </button>
          )}

          <button
            onClick={() => navigate('/agent-logs')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-100 hover:bg-cyan-200 text-cyan-800 border border-cyan-300 text-[11px] font-bold transition-colors"
          >
            <Cpu className="w-3.5 h-3.5" />
            <span>Agent Logs</span>
          </button>
        </div>

      </div>
    </div>
  );
};
