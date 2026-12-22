import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Navbar } from './components/Navbar';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { DashboardPage } from './pages/DashboardPage';
import { ExplorePage } from './pages/ExplorePage';
import { PlanPage } from './pages/PlanPage';
import { ManagePage } from './pages/ManagePage';
import { AgentLogsPage } from './pages/AgentLogsPage';
import { api } from './api/client';
import { User } from './types';

const queryClient = new QueryClient();

export const App: React.FC = () => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      api.getMe()
        .then((res) => {
          if (res.success && res.data) {
            setUser(res.data);
          }
        })
        .catch(() => {
          localStorage.removeItem('access_token');
          setUser(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const handleLoginSuccess = (userData: User, token: string) => {
    localStorage.setItem('access_token', token);
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    setUser(null);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center text-cyan-700 text-xs font-mono font-bold">
        Initializing Agentic Travel Intelligence...
      </div>
    );
  }

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-['Plus_Jakarta_Sans',sans-serif]">
          <Navbar user={user} onLogout={handleLogout} unreadCount={user ? 1 : 0} />
          <main className="flex-1">
            <Routes>
              <Route path="/" element={<LandingPage user={user} />} />
              <Route path="/login" element={<LoginPage onLoginSuccess={handleLoginSuccess} />} />
              <Route path="/register" element={<RegisterPage onRegisterSuccess={handleLoginSuccess} />} />
              
              {/* Authenticated Protected Routes */}
              <Route
                path="/dashboard"
                element={user ? <DashboardPage /> : <Navigate to="/login" replace />}
              />
              <Route
                path="/explore"
                element={user ? <ExplorePage /> : <Navigate to="/login" replace />}
              />
              <Route
                path="/plan"
                element={user ? <PlanPage /> : <Navigate to="/login" replace />}
              />
              <Route
                path="/manage"
                element={user ? <ManagePage /> : <Navigate to="/login" replace />}
              />
              <Route
                path="/agent-logs"
                element={user ? <AgentLogsPage /> : <Navigate to="/login" replace />}
              />
              
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </Router>
    </QueryClientProvider>
  );
};

export default App;
