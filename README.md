# AGENTIC TRAVEL INTELLIGENCE

Tagline:
> **Your journey. Your goals. One autonomous travel intelligence.**

**Agentic Travel Intelligence** is an autonomous travel-management platform that understands traveler goals in natural language, discovers suitable destinations (for both micro day trips and multi-day long distance journeys), plans and optimizes complete itineraries, continuously monitors travel conditions, and autonomously adapts interconnected travel dependencies when disruptions occur.

---

## 🌟 The Agentic Loop Architecture

```text
USER GOAL
   ↓
UNDERSTAND (Goal Parser Agent)
   ↓
PLAN (Destination & Planner Agents)
   ↓
OPTIMIZE (Optimization Agent)
   ↓
EXECUTE / SIMULATE (Provider Adapters & DB Persistence)
   ↓
MONITOR (Travel Event Listener)
   ↓
DETECT CHANGE (Flight Delay / Storm Event)
   ↓
REASON (Inter-Dependency Graph Traversal)
   ↓
RECOVER (Risk-Weighted Decision Agent)
   ↓
VERIFY (Human-in-the-Loop Approval Gate)
   ↓
UPDATED TRIP (Itinerary Version 2)
```

---

## 🚀 Key Platform Capabilities

1. **Natural-Language First Goal Extraction**: Converts raw user prompts ("I have Saturday free, ₹3,000, in Chennai with 2 friends, peaceful place") into structured budget, time, traveler, and style constraints.
2. **Semantic Destination Intelligence (Mode 1)**: Ranks candidate destinations for micro-trips and long distance trips based on distance matrix, total budget, and preference tag matching.
3. **Dependency-Aware Itinerary Planning (Mode 2)**: Constructs chronological itinerary items with explicit inter-dependencies (`Flight AI-502` ➔ `Airport Taxi` ➔ `Hotel Check-in` ➔ `Guided Tour`).
4. **Autonomous Disruption Management (Mode 3)**: Simulates flight delays (e.g. 5-hour delay on Air India AI-502), traverses the dependency graph, identifies downstream affected items (missed cab, late hotel checkin, activity conflict), and generates candidate recovery plans.
5. **Risk-Weighted Human Approval & Versioning**: Categorizes remediation actions by risk (`LOW`, `MEDIUM`, `HIGH`), requires explicit approval for high-risk actions, and upgrades itinerary from **Version 1** to **Version 2**.
6. **Agent Observability Telemetry**: Provides real-time execution logs for all AI agents (Planner, Destination, Optimizer, Disruption, Decision) with latencies and state input/output summaries.
7. **Zero-Dependency Fallbacks**: Includes adapters for Amadeus, OpenWeather, Google Maps, and OpenAI with automatic deterministic mock fallbacks when API keys are unconfigured.

---

## 🛠️ Technology Stack

### Frontend
- **Framework**: React 18 + TypeScript + Vite
- **Styling**: Tailwind CSS + Glassmorphism Design Tokens
- **Icons**: Lucide Icons
- **Routing**: React Router DOM v6
- **Data Fetching**: TanStack React Query + Axios API client

### Backend
- **Framework**: Python 3.12+ + FastAPI (Async REST Endpoints)
- **Database**: PostgreSQL / SQLite (via SQLAlchemy 2.0 ORM & Alembic)
- **Caching/State**: Redis / Memory Cache
- **Security**: JWT Access & Refresh Tokens + Password Hashing with bcrypt
- **Validation**: Pydantic v2 & Pydantic-Settings

### AI / Agent Architecture
- Stateful Agent Workflow Architecture
- Goal Parser Agent, Destination Agent, Planner Agent, Optimization Agent, Disruption Agent, Decision Agent
- Execution Telemetry Logging (`AgentRun` table)

---

## 📊 Database Architecture (17 Entity Tables)

- `users` & `refresh_tokens` & `user_preferences`
- `trips` & `trip_preferences`
- `destinations` & `places`
- `itineraries` & `itinerary_items`
- `dependencies` (Inter-dependency graph links)
- `travel_events` & `disruption_cases` & `affected_items`
- `recovery_plans` & `recovery_actions`
- `agent_runs` (Observability telemetry)
- `notifications` & `audit_logs`

---

## 💻 Quick Start & Execution Guide

### 1. Prerequisites
- Python 3.10+
- Node.js 18+

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Run FastAPI backend (Auto-seeds database with demo data on startup!)
uvicorn app.main:app --reload --port 8000
```
Backend API interactive documentation will be available at: `http://localhost:8000/docs`

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 🎯 Hackathon Quick Demo Scenario

1. Click **"One-Click Login"** with pre-filled demo credentials (`demo@travelintel.ai` / `password123`).
2. Try **Mode 1 (Explore)**: Enter prompt: *"I have Saturday free, ₹3,000, I'm in Chennai and I want to get out of the city with two friends."* View Pondicherry recommendation with 92% match score.
3. Try **Mode 3 (Live Manage)**: Select **Delhi Heritage & Culinary Tour** trip.
4. Click top demo bar button: **"⚡ Trigger 5-Hour Flight Delay"**.
5. Observe instant **Trip Disruption Alert Modal**:
   - Primary delay: Flight AI-502 delayed +5h.
   - Downstream impacted items: Airport transfer cab missed, hotel late check-in, Qutub Minar tour conflict.
   - Proposed Autonomous Recovery Plan (+₹250 budget impact, 94% goal retention score).
6. Click **"Approve & Update Itinerary (Version 2)"**.
7. Observe transition to **Itinerary Version 2** with green status badges!
8. Click **"Agent Logs"** to view live telemetry execution logs for all AI agents.

---

## 🧪 Testing

Run pytest suite for authentication, budget math, dependency graph traversal, and disruption recovery:
```bash
cd backend
pytest tests/test_backend.py -v
```

---

## 🐳 Docker Deployment

Run the complete production stack (PostgreSQL, Redis, FastAPI Backend, Vite Frontend):
```bash
docker-compose up --build
```
