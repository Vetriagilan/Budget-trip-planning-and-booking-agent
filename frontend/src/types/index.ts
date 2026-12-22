export interface UserPreference {
  budget_preference: string;
  travel_style: string;
  preferred_transport: string;
  preferred_accommodation: string;
  food_preferences: string[];
  activity_preferences: string[];
  comfort_level: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  avatar_url?: string;
  is_active: boolean;
  created_at: string;
  preferences?: UserPreference;
}


export interface ExtractedGoal {
  origin: string;
  destination?: string;
  traveler_count: number;
  budget: number;
  currency: string;
  duration: string;
  available_date?: string;
  preferences: string[];
  trip_type: string;
  budget_tier?: string;
  origin_lat?: number;
  origin_lon?: number;
}

export interface Place {
  id: string;
  name: string;
  category: string;
  description?: string;
  latitude: number;
  longitude: number;
  average_duration: number;
  estimated_cost: number;
  rating: number;
  tags: string[];
}

export interface Destination {
  id: string;
  name: string;
  country: string;
  state?: string;
  description?: string;
  latitude: number;
  longitude: number;
  destination_type: string;
  average_cost: number;
  tags: string[];
  places: Place[];
}

export interface DestinationRecommendation {
  destination: Destination;
  match_score: number;
  match_reasons: string[];
  estimated_travel_time: string;
  estimated_total_cost: number;
  distance_km?: number;
  duration_minutes?: number;
  budget_tier?: string;
  fits_budget?: boolean;
  maps_directions_url?: string;
  route_provider?: string;
  weather?: {
    temp_celsius: number;
    condition: string;
    rain_probability: number;
    season_rating: string;
    weather_advice: string;
  };
}


export interface ItineraryItem {
  id: string;
  item_type: string;
  title: string;
  description?: string;
  start_time: string;
  end_time: string;
  location: string;
  latitude?: number;
  longitude?: number;
  estimated_cost: number;
  provider?: string;
  external_reference?: string;
  status: string;
  sequence_order: number;
}

export interface Dependency {
  id: string;
  source_item_id: string;
  dependent_item_id: string;
  dependency_type: string;
  severity_if_broken: string;
}

export interface Itinerary {
  id: string;
  trip_id: string;
  version: number;
  status: string;
  total_estimated_cost: number;
  generated_by: string;
  created_at: string;
  items: ItineraryItem[];
}

export interface Trip {
  id: string;
  user_id: string;
  title: string;
  origin: string;
  destination: string;
  start_date: string;
  end_date: string;
  traveler_count: number;
  budget: number;
  currency: string;
  trip_type: string;
  status: string;
  primary_goal: string;
  created_at: string;
  active_itinerary?: Itinerary;
  dependencies: Dependency[];
}

export interface RecoveryAction {
  id: string;
  action_type: string;
  target_item_id: string;
  old_value: Record<string, any>;
  new_value: Record<string, any>;
  reason: string;
  risk_level: string;
  requires_confirmation: boolean;
  status: string;
}

export interface RecoveryPlan {
  id: string;
  disruption_id: string;
  summary: string;
  estimated_cost_change: number;
  goal_score: number;
  status: string;
  created_at: string;
  actions: RecoveryAction[];
}

export interface DisruptionCase {
  id: string;
  trip_id: string;
  event_id: string;
  status: string;
  impact_summary: string;
  severity: string;
  created_at: string;
  recovery_plans: RecoveryPlan[];
}

export interface AgentRun {
  id: string;
  trip_id?: string;
  agent_name: string;
  run_id: string;
  input_summary: Record<string, any>;
  output_summary: Record<string, any>;
  status: string;
  latency_ms: number;
  created_at: string;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface ResolvedLocation {
  name: string;
  state?: string;
  country?: string;
  formatted_address: string;
  latitude: number;
  longitude: number;
  provider: string;
}

export interface BudgetCheckResult {
  is_feasible: boolean;
  destination: string;
  origin: string;
  traveler_count: number;
  requested_days: number;
  user_budget: number;
  estimated_cost: number;
  budget_shortfall: number;
  suggested_days?: number | null;
  suggested_days_cost?: number | null;
  suggested_end_date?: string | null;
  raised_budget: number;
  budget_tier: string;
  distance_km: number;
  duration_minutes: number;
  route_provider: string;
  message: string;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
  };
}
