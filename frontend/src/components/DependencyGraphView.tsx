import React from 'react';
import { GitCommit, ArrowRight, ShieldCheck, AlertTriangle } from 'lucide-react';
import { Dependency, ItineraryItem } from '../types';

interface DependencyGraphViewProps {
  dependencies: Dependency[];
  items: ItineraryItem[];
}

export const DependencyGraphView: React.FC<DependencyGraphViewProps> = ({ dependencies, items }) => {
  if (!dependencies || dependencies.length === 0) {
    return (
      <div className="p-6 text-center glass-card rounded-2xl text-slate-500 text-xs">
        No explicit dependencies registered.
      </div>
    );
  }

  const getItemTitle = (id: string) => {
    const found = items.find((i) => i.id === id);
    return found ? found.title : id.slice(0, 8);
  };

  return (
    <div className="glass-card p-5 rounded-3xl space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <GitCommit className="w-5 h-5 text-cyan-600" />
          <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
            Inter-Dependency Synchronization Graph
          </h3>
        </div>
        <span className="text-[11px] text-cyan-800 font-mono font-bold">
          {dependencies.length} Graph Links Active
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {dependencies.map((dep, idx) => (
          <div
            key={dep.id || idx}
            className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 flex items-center justify-between text-xs hover:border-cyan-400 transition-colors shadow-sm"
          >
            <div className="flex items-center gap-2 max-w-[42%] truncate">
              <span className="w-2 h-2 rounded-full bg-cyan-600" />
              <span className="font-bold text-slate-800 truncate" title={getItemTitle(dep.source_item_id)}>
                {getItemTitle(dep.source_item_id)}
              </span>
            </div>

            <div className="flex flex-col items-center px-2">
              <ArrowRight className="w-4 h-4 text-cyan-600" />
              <span className="text-[9px] text-slate-500 uppercase font-mono font-bold mt-0.5">
                {dep.dependency_type}
              </span>
            </div>

            <div className="flex items-center gap-2 max-w-[42%] justify-end text-right truncate">
              <span className="font-bold text-slate-800 truncate" title={getItemTitle(dep.dependent_item_id)}>
                {getItemTitle(dep.dependent_item_id)}
              </span>
              <span
                className={`w-2 h-2 rounded-full ${
                  dep.severity_if_broken === 'CRITICAL' ? 'bg-rose-500' : 'bg-amber-500'
                }`}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
