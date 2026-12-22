import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Compass, Sparkles, ArrowRight, ShieldCheck, Cpu, MapPin, Zap, CheckCircle2 } from 'lucide-react';

interface LandingPageProps {
  user: any;
}

export const LandingPage: React.FC<LandingPageProps> = ({ user }) => {
  const [prompt, setPrompt] = useState(
    "I have Saturday free, ₹3,000, I'm in Chennai and I want to get out of the city with two friends. Somewhere peaceful but fun."
  );
  const navigate = useNavigate();

  const handleTryGoal = (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
    } else {
      navigate(`/explore?prompt=${encodeURIComponent(prompt)}`);
    }
  };

  return (
    <div className="min-h-screen space-y-20 pb-20">
      
      {/* Hero Section */}
      <section className="relative pt-12 lg:pt-20 px-4 max-w-6xl mx-auto text-center space-y-8">
        
        {/* Glow backdrop */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-cyan-400/15 blur-[120px] rounded-full pointer-events-none" />

        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-cyan-100 border border-cyan-300 text-cyan-800 text-xs font-bold shadow-sm">
          <Sparkles className="w-4 h-4 text-cyan-600 animate-spin-slow" />
          <span>Next-Generation Autonomous Travel Orchestration</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 max-w-4xl mx-auto leading-tight">
          Your journey. Your goals. <br />
          <span className="bg-clip-text text-transparent bg-gradient-to-r from-cyan-600 via-sky-600 to-indigo-600">
            One autonomous travel intelligence.
          </span>
        </h1>

        <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
          Not just an itinerary generator. Agentic Travel Intelligence continuously monitors conditions, resolves travel disruptions autonomously, and synchronizes interconnected travel dependencies.
        </p>

        {/* Natural Language Goal Input Card */}
        <div className="max-w-2xl mx-auto glass-card p-3.5 rounded-3xl border border-slate-200 shadow-xl">
          <form onSubmit={handleTryGoal} className="flex flex-col sm:flex-row gap-2">
            <div className="relative flex-1">
              <input
                type="text"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe your trip naturally (e.g. Saturday in Chennai, ₹3000)..."
                className="w-full bg-slate-50 text-slate-900 placeholder-slate-400 text-xs sm:text-sm px-4 py-3.5 rounded-2xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
              />
            </div>
            <button
              type="submit"
              className="flex items-center justify-center gap-2 px-6 py-3.5 rounded-2xl bg-gradient-to-r from-cyan-600 to-indigo-600 text-white text-xs sm:text-sm font-extrabold shadow-md shadow-cyan-600/20 hover:opacity-95 transition-all"
            >
              <span>{user ? 'Explore Goals' : 'Sign In to Explore'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
          <div className="flex items-center justify-between text-[11px] text-slate-500 px-3 mt-2 font-medium">
            <span>✨ Automatically matches destinations by location & budget</span>
            <span className="text-cyan-700 font-bold">Authentication required</span>
          </div>
        </div>

        {/* Quick Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-8 text-left max-w-5xl mx-auto">
          
          <div className="glass-card p-6 rounded-2xl space-y-3 glass-card-hover">
            <div className="w-12 h-12 rounded-2xl bg-cyan-100 border border-cyan-200 text-cyan-700 flex items-center justify-center">
              <Compass className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Semantic Destination Intelligence</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Finds optimal candidate destinations for micro day trips and multi-day long trips based on origin location, distance matrix, and travel budget.
            </p>
          </div>

          <div className="glass-card p-6 rounded-2xl space-y-3 glass-card-hover">
            <div className="w-12 h-12 rounded-2xl bg-rose-100 border border-rose-200 text-rose-700 flex items-center justify-center">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Predictive Disruption Recovery</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Detects flight delays and weather storms in real-time, traverses the inter-dependency graph, and proposes risk-evaluated recovery plans.
            </p>
          </div>

          <div className="glass-card p-6 rounded-2xl space-y-3 glass-card-hover">
            <div className="w-12 h-12 rounded-2xl bg-indigo-100 border border-indigo-200 text-indigo-700 flex items-center justify-center">
              <Cpu className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">Inter-Dependency Synchronization</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Maintains explicit links between flights, airport taxis, hotel check-ins, and scheduled activities so no detail breaks when delays happen.
            </p>
          </div>

        </div>

      </section>

    </div>
  );
};
