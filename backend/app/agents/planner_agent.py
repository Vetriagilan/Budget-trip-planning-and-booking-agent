from typing import Dict, List, Any
import uuid

def generate_itinerary_plan(
    origin: str,
    destination: str,
    start_date: str,
    end_date: str,
    traveler_count: int,
    budget: float,
    trip_type: str,
    primary_goal: str
) -> Dict[str, Any]:
    """
    Generates a structured, realistic itinerary plan with items and dependency mappings.
    Handles Day Trips (Pondicherry micro-trips) and Multi-Day Flight Trips (Delhi/Goa).
    """
    items = []
    dependencies = []
    
    # CASE 1: Day Trip / Micro Trip (e.g., Chennai -> Pondicherry)
    if trip_type in ["DAY_TRIP", "MICRO_TRIP"] or "Pondicherry" in destination:
        item_1_id = str(uuid.uuid4())
        item_2_id = str(uuid.uuid4())
        item_3_id = str(uuid.uuid4())
        item_4_id = str(uuid.uuid4())
        item_5_id = str(uuid.uuid4())
        item_6_id = str(uuid.uuid4())

        cost_per_person = budget / max(traveler_count, 1)

        items = [
            {
                "id": item_1_id,
                "item_type": "BUS",
                "title": f"Early Morning Drive from {origin} to {destination}",
                "description": "Scenic drive along East Coast Road with coastal views.",
                "start_time": f"{start_date}T06:30:00",
                "end_time": f"{start_date}T09:30:00",
                "location": f"{origin} ECR Toll Gate",
                "latitude": 13.0827,
                "longitude": 80.2707,
                "estimated_cost": 400.0 * traveler_count,
                "provider": "Intercity Express Shuttle",
                "external_reference": "BUS-ECR-0630",
                "status": "SCHEDULED",
                "sequence_order": 1
            },
            {
                "id": item_2_id,
                "item_type": "RESTAURANT",
                "title": "French Bakery Breakfast at Baker Street",
                "description": "Artisanal croissants, quiche, and fresh coffee in the French Quarter.",
                "start_time": f"{start_date}T09:45:00",
                "end_time": f"{start_date}T10:45:00",
                "location": "Bussy Street, White Town, Pondicherry",
                "latitude": 11.9338,
                "longitude": 79.8335,
                "estimated_cost": 250.0 * traveler_count,
                "provider": "Baker Street Café",
                "external_reference": "RES-BK-0945",
                "status": "SCHEDULED",
                "sequence_order": 2
            },
            {
                "id": item_3_id,
                "item_type": "ACTIVITY",
                "title": "Promenade Beach & Heritage French Quarter Walking Tour",
                "description": "Explore yellow colonial villas, Sri Aurobindo Ashram, and Rock Beach.",
                "start_time": f"{start_date}T11:00:00",
                "end_time": f"{start_date}T13:30:00",
                "location": "Rock Beach Promenade",
                "latitude": 11.9340,
                "longitude": 79.8350,
                "estimated_cost": 150.0 * traveler_count,
                "provider": "Heritage Walking Tours",
                "external_reference": "ACT-WALK-1100",
                "status": "SCHEDULED",
                "sequence_order": 3
            },
            {
                "id": item_4_id,
                "item_type": "RESTAURANT",
                "title": "Seafood Lunch at Villa Shanti",
                "description": "Courtyard dining with classic Franco-Tamil fusion cuisine.",
                "start_time": f"{start_date}T13:45:00",
                "end_time": f"{start_date}T15:00:00",
                "location": "Suffren Street, White Town",
                "latitude": 11.9320,
                "longitude": 79.8328,
                "estimated_cost": 500.0 * traveler_count,
                "provider": "Villa Shanti Restaurant",
                "external_reference": "RES-VS-1345",
                "status": "SCHEDULED",
                "sequence_order": 4
            },
            {
                "id": item_5_id,
                "item_type": "ACTIVITY",
                "title": "Auroville Matrimandir & Peaceful Community Visit",
                "description": "Visit the iconic Matrimandir viewing point and tranquil botanical gardens.",
                "start_time": f"{start_date}T15:30:00",
                "end_time": f"{start_date}T18:00:00",
                "location": "Auroville Visitor Centre",
                "latitude": 11.9900,
                "longitude": 79.8100,
                "estimated_cost": 100.0 * traveler_count,
                "provider": "Auroville Visitor Services",
                "external_reference": "ACT-AUR-1530",
                "status": "SCHEDULED",
                "sequence_order": 5
            },
            {
                "id": item_6_id,
                "item_type": "BUS",
                "title": f"Evening Return Journey from {destination} to {origin}",
                "description": "Comfortable return drive back home.",
                "start_time": f"{start_date}T18:30:00",
                "end_time": f"{start_date}T21:30:00",
                "location": "Pondicherry Bus Stand",
                "latitude": 11.9300,
                "longitude": 79.8200,
                "estimated_cost": 400.0 * traveler_count,
                "provider": "Intercity Express Shuttle",
                "external_reference": "BUS-RET-1830",
                "status": "SCHEDULED",
                "sequence_order": 6
            }
        ]

        dependencies = [
            {
                "source_item_id": item_1_id,
                "dependent_item_id": item_2_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "CRITICAL"
            },
            {
                "source_item_id": item_2_id,
                "dependent_item_id": item_3_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "MEDIUM"
            },
            {
                "source_item_id": item_3_id,
                "dependent_item_id": item_4_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "MEDIUM"
            },
            {
                "source_item_id": item_4_id,
                "dependent_item_id": item_5_id,
                "dependency_type": "LOCATION_TRANSFER",
                "severity_if_broken": "MEDIUM"
            },
            {
                "source_item_id": item_5_id,
                "dependent_item_id": item_6_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "CRITICAL"
            }
        ]

    # CASE 2: Multi-day Flight Trip (e.g., Delhi / Goa)
    else:
        item_flt_id = str(uuid.uuid4())
        item_taxi_id = str(uuid.uuid4())
        item_hotel_id = str(uuid.uuid4())
        item_act1_id = str(uuid.uuid4())
        item_din_id = str(uuid.uuid4())

        items = [
            {
                "id": item_flt_id,
                "item_type": "FLIGHT",
                "title": f"Flight AI-502 from {origin} to {destination}",
                "description": "Non-stop morning flight.",
                "start_time": f"{start_date}T08:00:00",
                "end_time": f"{start_date}T10:45:00",
                "location": f"{origin} International Airport (MAA)",
                "latitude": 12.9941,
                "longitude": 80.1709,
                "estimated_cost": 4500.0 * traveler_count,
                "provider": "Air India",
                "external_reference": "AI-502",
                "status": "SCHEDULED",
                "sequence_order": 1
            },
            {
                "id": item_taxi_id,
                "item_type": "TAXI",
                "title": f"Airport Transfer Taxi to Hotel in {destination}",
                "description": "Pre-booked AC cab from airport terminal.",
                "start_time": f"{start_date}T11:15:00",
                "end_time": f"{start_date}T12:15:00",
                "location": f"{destination} Airport Arrivals Terminal",
                "latitude": 28.5562,
                "longitude": 77.1000,
                "estimated_cost": 800.0,
                "provider": "Uber Airport Fleet",
                "external_reference": "TAX-UBER-1115",
                "status": "SCHEDULED",
                "sequence_order": 2
            },
            {
                "id": item_hotel_id,
                "item_type": "HOTEL",
                "title": f"Check-in at The Grand Hotel {destination}",
                "description": "Deluxe Room with breakfast included.",
                "start_time": f"{start_date}T12:30:00",
                "end_time": f"{end_date}T11:00:00",
                "location": f"Connaught Place, {destination}",
                "latitude": 28.6315,
                "longitude": 77.2167,
                "estimated_cost": 4000.0,
                "provider": "The Grand Hotel",
                "external_reference": "HTL-CP-2026",
                "status": "SCHEDULED",
                "sequence_order": 3
            },
            {
                "id": item_act1_id,
                "item_type": "ACTIVITY",
                "title": "Guided Historic Tour of Qutub Minar & Mehrauli Complex",
                "description": "UNESCO World Heritage site heritage exploration.",
                "start_time": f"{start_date}T15:30:00",
                "end_time": f"{start_date}T18:00:00",
                "location": "Mehrauli, New Delhi",
                "latitude": 28.5245,
                "longitude": 77.1855,
                "estimated_cost": 300.0 * traveler_count,
                "provider": "Delhi Heritage Walk",
                "external_reference": "ACT-QUTUB-1530",
                "status": "SCHEDULED",
                "sequence_order": 4
            },
            {
                "id": item_din_id,
                "item_type": "RESTAURANT",
                "title": "Mughlai Dinner at Bukhara",
                "description": "Renowned North Indian dining experience.",
                "start_time": f"{start_date}T19:30:00",
                "end_time": f"{start_date}T21:30:00",
                "location": "ITC Maurya, Chanakyapuri",
                "latitude": 28.5975,
                "longitude": 77.1735,
                "estimated_cost": 1500.0 * traveler_count,
                "provider": "Bukhara Restaurant",
                "external_reference": "RES-BUK-1930",
                "status": "SCHEDULED",
                "sequence_order": 5
            }
        ]

        dependencies = [
            {
                "source_item_id": item_flt_id,
                "dependent_item_id": item_taxi_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "CRITICAL"
            },
            {
                "source_item_id": item_taxi_id,
                "dependent_item_id": item_hotel_id,
                "dependency_type": "CHECKIN_CHECKOUT",
                "severity_if_broken": "CRITICAL"
            },
            {
                "source_item_id": item_hotel_id,
                "dependent_item_id": item_act1_id,
                "dependency_type": "LOCATION_TRANSFER",
                "severity_if_broken": "MEDIUM"
            },
            {
                "source_item_id": item_act1_id,
                "dependent_item_id": item_din_id,
                "dependency_type": "SCHEDULE_AFTER",
                "severity_if_broken": "LOW"
            }
        ]

    total_cost = sum(i["estimated_cost"] for i in items)

    return {
        "total_estimated_cost": total_cost,
        "items": items,
        "dependencies": dependencies
    }
