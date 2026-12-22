import axios from 'axios';
import {
  ApiResponse, User, ExtractedGoal, DestinationRecommendation,
  Destination, Trip, DisruptionCase, AgentRun, Notification,
  ResolvedLocation, BudgetCheckResult
} from '../types';

const API_BASE = '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const api = {
  // Auth
  register: async (email: string, password: string, fullName: string) => {
    const res = await apiClient.post<ApiResponse<any>>('/auth/register', { email, password, full_name: fullName });
    return res.data;
  },
  login: async (email: string, password: string) => {
    const res = await apiClient.post<ApiResponse<any>>('/auth/login', { email, password });
    return res.data;
  },
  getMe: async () => {
    const res = await apiClient.get<ApiResponse<User>>('/auth/me');
    return res.data;
  },

  // Goal & Destinations
  parseGoal: async (prompt: string) => {
    const res = await apiClient.post<ApiResponse<ExtractedGoal>>('/destinations/parse-goal', { prompt });
    return res.data;
  },
  recommendDestinations: async (goal: ExtractedGoal) => {
    const res = await apiClient.post<ApiResponse<DestinationRecommendation[]>>('/destinations/recommend', goal);
    return res.data;
  },
  getDestinations: async () => {
    const res = await apiClient.get<ApiResponse<Destination[]>>('/destinations');
    return res.data;
  },
  resolveLocation: async (payload: { query?: string; latitude?: number; longitude?: number }) => {
    const res = await apiClient.post<ApiResponse<ResolvedLocation>>('/destinations/resolve-location', payload);
    return res.data;
  },

  // Trips
  checkBudget: async (payload: any) => {
    const res = await apiClient.post<ApiResponse<BudgetCheckResult>>('/trips/check-budget', payload);
    return res.data;
  },
  createTrip: async (tripData: any) => {
    const res = await apiClient.post<ApiResponse<Trip>>('/trips', tripData);
    return res.data;
  },
  getUserTrips: async () => {
    const res = await apiClient.get<ApiResponse<Trip[]>>('/trips');
    return res.data;
  },
  getTrip: async (tripId: string) => {
    const res = await apiClient.get<ApiResponse<Trip>>(`/trips/${tripId}`);
    return res.data;
  },
  deleteTrip: async (tripId: string) => {
    const res = await apiClient.delete<ApiResponse<any>>(`/trips/${tripId}`);
    return res.data;
  },

  // Disruption & Recovery
  simulateDisruption: async (tripId: string, disruptionData: { event_type: string; delay_hours?: number; title?: string; description?: string }) => {
    const res = await apiClient.post<ApiResponse<DisruptionCase>>(`/trips/${tripId}/simulate-disruption`, disruptionData);
    return res.data;
  },
  approveRecoveryPlan: async (planId: string) => {
    const res = await apiClient.post<ApiResponse<Trip>>(`/recovery-plans/${planId}/approve`);
    return res.data;
  },

  // Observability & Notifications
  getAgentRuns: async () => {
    const res = await apiClient.get<ApiResponse<AgentRun[]>>('/agent-runs');
    return res.data;
  },
  getNotifications: async () => {
    const res = await apiClient.get<ApiResponse<Notification[]>>('/notifications');
    return res.data;
  },
  markNotificationRead: async (id: string) => {
    const res = await apiClient.patch<ApiResponse<Notification>>(`/notifications/${id}/read`);
    return res.data;
  }
};
