import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Compass, LogIn, Sparkles, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';

interface LoginPageProps {
  onLoginSuccess: (user: any, token: string) => void;
}

export const LoginPage: React.FC<LoginPageProps> = ({ onLoginSuccess }) => {
  const [email, setEmail] = useState('demo@travelintel.ai');
  const [password, setPassword] = useState('password123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await api.login(email, password);
      if (res.success && res.data) {
        onLoginSuccess(res.data.user, res.data.access_token);
        navigate('/dashboard');
      } else {
        setError(res.error?.message || 'Login failed');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Invalid email or password');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickDemoLogin = async () => {
    setEmail('demo@travelintel.ai');
    setPassword('password123');
    setLoading(true);
    try {
      const res = await api.login('demo@travelintel.ai', 'password123');
      if (res.success && res.data) {
        onLoginSuccess(res.data.user, res.data.access_token);
        navigate('/dashboard');
      }
    } catch (err) {
      setError('Demo login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[80vh] flex items-center justify-center px-4">
      <div className="w-full max-w-md glass-card p-8 rounded-3xl border border-slate-200 space-y-6 shadow-xl">
        
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-cyan-600 to-indigo-600 mx-auto flex items-center justify-center shadow-md shadow-cyan-600/20">
            <Compass className="w-7 h-7 text-white" />
          </div>
          <h2 className="text-2xl font-extrabold text-slate-900">Authentication Required</h2>
          <p className="text-xs text-slate-500">Sign in to access AI travel orchestration & recommendations</p>
        </div>

        {/* Quick Demo Login Box */}
        <div className="p-4 rounded-2xl bg-cyan-50 border border-cyan-200 text-xs flex items-center justify-between">
          <div className="space-y-0.5">
            <span className="font-extrabold text-cyan-900 flex items-center gap-1">
              <Sparkles className="w-3.5 h-3.5 text-cyan-600" /> Hackathon Demo Credentials
            </span>
            <div className="text-[11px] text-slate-700 font-mono">demo@travelintel.ai</div>
          </div>
          <button
            type="button"
            onClick={handleQuickDemoLogin}
            disabled={loading}
            className="px-3.5 py-2 rounded-xl bg-cyan-600 text-white font-extrabold text-[11px] hover:bg-cyan-700 transition-colors shadow-sm"
          >
            One-Click Login
          </button>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold">
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="w-full bg-slate-50 text-slate-900 text-xs px-3.5 py-2.5 rounded-xl border border-slate-300 focus:outline-none focus:border-cyan-600 focus:bg-white"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 rounded-xl bg-gradient-to-r from-cyan-600 to-indigo-600 text-white font-extrabold text-xs shadow-md shadow-cyan-600/20 hover:opacity-95 transition-all disabled:opacity-50 flex items-center justify-center gap-2"
          >
            <LogIn className="w-4 h-4" />
            <span>{loading ? 'Authenticating...' : 'Sign In'}</span>
          </button>
        </form>

        <div className="text-center text-xs text-slate-500">
          Don't have an account?{' '}
          <Link to="/register" className="text-cyan-700 font-bold hover:underline">
            Register here
          </Link>
        </div>

      </div>
    </div>
  );
};
