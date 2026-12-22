import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from app.main import app
from app.database import Base, get_db
from app.agents.disruption_agent import analyze_disruption_impact
from app.agents.optimizer_agent import optimize_and_score_itinerary

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_auth_flow():
    # Register
    res = client.post("/api/v1/auth/register", json={
        "email": "testuser@example.com",
        "password": "securepassword123",
        "full_name": "Test User"
    })
    assert res.status_code == 200
    data = res.json()["data"]
    assert "access_token" in data
    token = data["access_token"]

    # Me
    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["data"]["email"] == "testuser@example.com"

def test_budget_calculation():
    items = [
        {"estimated_cost": 4500.0},
        {"estimated_cost": 800.0},
        {"estimated_cost": 4000.0}
    ]
    res = optimize_and_score_itinerary(items, budget=10000.0)
    assert res["total_estimated_cost"] == 9300.0
    assert res["within_budget"] is True
    assert res["budget_remaining"] == 700.0
    assert res["overall_score"] > 70

def test_disruption_dependency_traversal():
    event = {"event_type": "FLIGHT_DELAY", "delay_hours": 5}
    items = [
        {"id": "item-flt", "item_type": "FLIGHT", "title": "Flight AI-502"},
        {"id": "item-taxi", "item_type": "TAXI", "title": "Airport Taxi"},
        {"id": "item-hotel", "item_type": "HOTEL", "title": "Hotel Checkin"}
    ]
    deps = [
        {"source_item_id": "item-flt", "dependent_item_id": "item-taxi", "severity_if_broken": "CRITICAL"},
        {"source_item_id": "item-taxi", "dependent_item_id": "item-hotel", "severity_if_broken": "CRITICAL"}
    ]

    analysis = analyze_disruption_impact(event, items, deps)
    assert len(analysis["affected_items"]) == 3
    assert analysis["severity"] == "CRITICAL"
    assert analysis["affected_items"][1]["impact_type"] == "MISSED_TRANSFER"
