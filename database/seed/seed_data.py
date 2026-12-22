import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../backend')))

from app.database import engine, Base, SessionLocal
from app.models.models import (
    User, UserPreference, Destination, Place, Trip, TripPreference,
    Itinerary, ItineraryItem, Dependency, TravelEvent, DisruptionCase,
    AffectedItem, RecoveryPlan, RecoveryAction, Notification
)
from app.security import hash_password

def seed_database():
    print("[SEED] Seeding database with expanded multi-location destination catalog...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Create Demo User
        demo_user = db.query(User).filter(User.email == "demo@travelintel.ai").first()
        if not demo_user:
            demo_user = User(
                email="demo@travelintel.ai",
                password_hash=hash_password("password123"),
                full_name="Alex Mercer",
                role="USER"
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

            user_pref = UserPreference(
                user_id=demo_user.id,
                budget_preference="BALANCED",
                travel_style="PEACEFUL",
                food_preferences=["VEGETARIAN", "LOCAL_STREET_FOOD"],
                activity_preferences=["HERITAGE", "BEACH", "NATURE"]
            )
            db.add(user_pref)
            db.commit()

        # 2. Expanded Destination Catalog (Multi-region & Multi-budget)
        destinations_data = [
            # SOUTH INDIA
            {
                "name": "Pondicherry",
                "country": "India",
                "state": "Tamil Nadu",
                "description": "Former French colony offering cobblestone streets, mustard-yellow villas, peaceful beaches, and artisanal bakeries.",
                "latitude": 11.9416, "longitude": 79.8083,
                "destination_type": "NEARBY", "average_cost": 1800.0,
                "tags": ["peaceful", "beach", "french_quarter", "heritage", "food", "nearby"],
                "places": [
                    ("Baker Street Café", "RESTAURANT", "Famous French bakery with fresh croissants", 11.9338, 79.8335, 45, 250.0, 4.7, ["food"]),
                    ("Promenade Rock Beach", "ATTRACTION", "Iconic 1.2km seafront boardwalk", 11.9340, 79.8350, 90, 0.0, 4.8, ["beach"]),
                    ("Auroville Matrimandir", "ATTRACTION", "Experimental township dedicated to human unity", 11.9900, 79.8100, 120, 100.0, 4.6, ["peaceful"])
                ]
            },
            {
                "name": "Mahabalipuram",
                "country": "India",
                "state": "Tamil Nadu",
                "description": "Ancient coastal town renowned for 7th-century UNESCO rock-cut Shore Temples and stone carvings.",
                "latitude": 12.6269, "longitude": 80.1927,
                "destination_type": "NEARBY", "average_cost": 1200.0,
                "tags": ["heritage", "beach", "monuments", "sculptures", "peaceful", "nearby"],
                "places": [
                    ("Shore Temple", "ATTRACTION", "7th-century Dravidian granite temple complex", 12.6167, 80.1994, 90, 150.0, 4.8, ["heritage"]),
                    ("Pancha Rathas", "ATTRACTION", "Monolithic rock-cut chariot structures", 12.6133, 80.1925, 60, 100.0, 4.7, ["monuments"])
                ]
            },
            {
                "name": "Ooty",
                "country": "India",
                "state": "Tamil Nadu",
                "description": "Nilgiri hill station surrounded by misty tea plantations, botanical gardens, and cool climate.",
                "latitude": 11.4102, "longitude": 76.6950,
                "destination_type": "DOMESTIC", "average_cost": 6500.0,
                "tags": ["hill_station", "nature", "tea_gardens", "peaceful", "cool"],
                "places": [
                    ("Doddabetta Peak", "ATTRACTION", "Highest mountain peak in Nilgiri hills", 11.4005, 76.7347, 90, 100.0, 4.6, ["scenic"]),
                    ("Ooty Botanical Gardens", "ATTRACTION", "Lush 55-acre terraced garden", 11.4170, 76.7130, 90, 50.0, 4.5, ["nature"])
                ]
            },
            {
                "name": "Munnar",
                "country": "India",
                "state": "Kerala",
                "description": "Lush green hill station in Kerala's Western Ghats famous for emerald tea estates and waterfalls.",
                "latitude": 10.0889, "longitude": 77.0595,
                "destination_type": "DOMESTIC", "average_cost": 7500.0,
                "tags": ["nature", "tea_gardens", "peaceful", "hills", "scenic"],
                "places": [
                    ("Tea Museum & Estate", "ATTRACTION", "Guided tea processing tour & tasting", 10.0950, 77.0650, 90, 200.0, 4.7, ["tea"])
                ]
            },
            # NORTH INDIA
            {
                "name": "Delhi",
                "country": "India",
                "state": "Delhi NCR",
                "description": "India's historic capital combining Mughal monuments, vibrant bazaars, and modern metropolis.",
                "latitude": 28.6139, "longitude": 77.2090,
                "destination_type": "DOMESTIC", "average_cost": 22000.0,
                "tags": ["heritage", "monuments", "food", "culture", "flight_destination"],
                "places": [
                    ("Qutub Minar Complex", "ATTRACTION", "UNESCO World Heritage 73m victory tower", 28.5245, 77.1855, 120, 300.0, 4.7, ["heritage"]),
                    ("Bukhara Restaurant", "RESTAURANT", "Iconic North Indian tandoori dining", 28.5975, 77.1735, 120, 1500.0, 4.9, ["food"])
                ]
            },
            {
                "name": "Agra",
                "country": "India",
                "state": "Uttar Pradesh",
                "description": "Home to the world-famous Taj Mahal and majestic Agra Fort along the Yamuna River.",
                "latitude": 27.1767, "longitude": 78.0081,
                "destination_type": "NEARBY", "average_cost": 3500.0,
                "tags": ["heritage", "wonders_of_world", "monuments", "culture", "nearby"],
                "places": [
                    ("Taj Mahal", "ATTRACTION", "White marble mausoleum built by Shah Jahan", 27.1751, 78.0421, 150, 500.0, 4.9, ["wonder"])
                ]
            },
            {
                "name": "Rishikesh",
                "country": "India",
                "state": "Uttarakhand",
                "description": "Yoga capital of the world set against the Himalayan foothills and sacred Ganges river.",
                "latitude": 30.0869, "longitude": 78.2676,
                "destination_type": "DOMESTIC", "average_cost": 4500.0,
                "tags": ["peaceful", "spirituality", "adventure", "river_rafting", "nature"],
                "places": [
                    ("Lakshman Jhula & Beatles Ashram", "ATTRACTION", "Suspension bridge and peaceful meditation ashram", 30.1245, 78.3220, 120, 100.0, 4.7, ["peaceful"])
                ]
            },
            {
                "name": "Jaipur",
                "country": "India",
                "state": "Rajasthan",
                "description": "The Pink City of Rajasthan known for majestic palaces, Amber Fort, and royal heritage.",
                "latitude": 26.9124, "longitude": 75.7873,
                "destination_type": "DOMESTIC", "average_cost": 9500.0,
                "tags": ["heritage", "palaces", "culture", "shopping", "royalty"],
                "places": [
                    ("Amber Palace", "ATTRACTION", "Hilltop fort palace with intricate mirror work", 26.9855, 75.8513, 150, 500.0, 4.8, ["palace"])
                ]
            },
            # WEST INDIA
            {
                "name": "Goa",
                "country": "India",
                "state": "Goa",
                "description": "Coastal tropical paradise with golden palm-lined beaches, Portuguese architecture, and beach shacks.",
                "latitude": 15.2993, "longitude": 74.1240,
                "destination_type": "DOMESTIC", "average_cost": 18000.0,
                "tags": ["beach", "party", "relax", "seafood", "fun"],
                "places": [
                    ("Palolem Beach", "ATTRACTION", "Crescent-shaped serene beach in South Goa", 15.0100, 74.0200, 180, 0.0, 4.8, ["beach"])
                ]
            },
            {
                "name": "Lonavala",
                "country": "India",
                "state": "Maharashtra",
                "description": "Picturesque hill station near Mumbai & Pune with lush valleys, waterfalls, and Karla caves.",
                "latitude": 18.7557, "longitude": 73.4091,
                "destination_type": "NEARBY", "average_cost": 2800.0,
                "tags": ["nearby", "hills", "waterfalls", "nature", "peaceful"],
                "places": [
                    ("Tiger's Leap Viewpoint", "ATTRACTION", "Cliff edge with panoramic valley views", 18.7300, 73.4200, 90, 50.0, 4.6, ["viewpoint"])
                ]
            },
            # INTERNATIONAL
            {
                "name": "Bangkok",
                "country": "Thailand",
                "state": "Bangkok Province",
                "description": "Vibrant South-East Asian hub famous for ornate shrines, floating markets, and street food.",
                "latitude": 13.7563, "longitude": 100.5018,
                "destination_type": "INTERNATIONAL", "average_cost": 45000.0,
                "tags": ["international", "street_food", "shopping", "culture", "fun"],
                "places": [
                    ("Grand Palace & Wat Phra Kaew", "ATTRACTION", "Royal palace complex with Emerald Buddha", 13.7500, 100.4913, 180, 800.0, 4.8, ["heritage"])
                ]
            },
            {
                "name": "Dubai",
                "country": "United Arab Emirates",
                "state": "Dubai",
                "description": "Global luxury destination featuring futuristic skyscrapers, desert safaris, and ultra-modern shopping.",
                "latitude": 25.2048, "longitude": 55.2708,
                "destination_type": "INTERNATIONAL", "average_cost": 85000.0,
                "tags": ["international", "luxury", "shopping", "modern", "desert"],
                "places": [
                    ("Burj Khalifa Observatory", "ATTRACTION", "Observation deck atop world's tallest tower", 25.1972, 55.2744, 120, 3500.0, 4.9, ["skyline"])
                ]
            }
        ]

        for d_data in destinations_data:
            existing = db.query(Destination).filter(Destination.name == d_data["name"]).first()
            if not existing:
                dest = Destination(
                    name=d_data["name"],
                    country=d_data["country"],
                    state=d_data["state"],
                    description=d_data["description"],
                    latitude=d_data["latitude"],
                    longitude=d_data["longitude"],
                    destination_type=d_data["destination_type"],
                    average_cost=d_data["average_cost"],
                    tags=d_data["tags"]
                )
                db.add(dest)
                db.commit()
                db.refresh(dest)

                for p_tuple in d_data.get("places", []):
                    place = Place(
                        destination_id=dest.id,
                        name=p_tuple[0],
                        category=p_tuple[1],
                        description=p_tuple[2],
                        latitude=p_tuple[3],
                        longitude=p_tuple[4],
                        average_duration=p_tuple[5],
                        estimated_cost=p_tuple[6],
                        rating=p_tuple[7],
                        tags=p_tuple[8]
                    )
                    db.add(place)
                db.commit()

        # 3. Seed Sample Delhi Flight Trip for Disruption Testing
        delhi_trip = db.query(Trip).filter(Trip.title == "Delhi Heritage & Culinary Tour").first()
        if not delhi_trip:
            delhi_trip = Trip(
                user_id=demo_user.id,
                title="Delhi Heritage & Culinary Tour",
                origin="Chennai",
                destination="Delhi",
                start_date="2026-09-15",
                end_date="2026-09-18",
                traveler_count=1,
                budget=25000.0,
                currency="INR",
                trip_type="DOMESTIC",
                status="PLANNED",
                primary_goal="Explore historic monuments and experience authentic Mughlai cuisine."
            )
            db.add(delhi_trip)
            db.commit()
            db.refresh(delhi_trip)

            db.add(TripPreference(trip_id=delhi_trip.id, budget_weight=0.30, comfort_weight=0.30, time_weight=0.20, experience_weight=0.20))

            itin_delhi = Itinerary(
                trip_id=delhi_trip.id,
                version=1,
                status="ACTIVE",
                total_estimated_cost=11100.0,
                generated_by="Autonomous Planner Agent"
            )
            db.add(itin_delhi)
            db.commit()
            db.refresh(itin_delhi)

            flt_item = ItineraryItem(
                itinerary_id=itin_delhi.id,
                item_type="FLIGHT",
                title="Flight AI-502 from Chennai to Delhi",
                description="Non-stop morning flight on Air India.",
                start_time="2026-09-15T08:00:00",
                end_time="2026-09-15T10:45:00",
                location="Chennai Airport (MAA)",
                latitude=12.9941,
                longitude=80.1709,
                estimated_cost=4500.0,
                provider="Air India",
                external_reference="AI-502",
                status="SCHEDULED",
                sequence_order=1
            )
            db.add(flt_item)

            taxi_item = ItineraryItem(
                itinerary_id=itin_delhi.id,
                item_type="TAXI",
                title="Airport Transfer Cab to Connaught Place",
                description="Pre-booked sedan cab waiting at Terminal 3.",
                start_time="2026-09-15T11:15:00",
                end_time="2026-09-15T12:15:00",
                location="Indira Gandhi International Airport (DEL)",
                latitude=28.5562,
                longitude=77.1000,
                estimated_cost=800.0,
                provider="Uber Airport Fleet",
                external_reference="TAX-UBER-1115",
                status="SCHEDULED",
                sequence_order=2
            )
            db.add(taxi_item)

            hotel_item = ItineraryItem(
                itinerary_id=itin_delhi.id,
                item_type="HOTEL",
                title="Check-in at The Grand Heritage Hotel",
                description="Executive Room with breakfast included.",
                start_time="2026-09-15T12:30:00",
                end_time="2026-09-18T11:00:00",
                location="Connaught Place, New Delhi",
                latitude=28.6315,
                longitude=77.2167,
                estimated_cost=4000.0,
                provider="The Grand Heritage Hotel",
                external_reference="HTL-CP-2026",
                status="SCHEDULED",
                sequence_order=3
            )
            db.add(hotel_item)

            act_item = ItineraryItem(
                itinerary_id=itin_delhi.id,
                item_type="ACTIVITY",
                title="Guided Heritage Tour of Qutub Minar",
                description="Private guided tour of UNESCO victory tower complex.",
                start_time="2026-09-15T15:30:00",
                end_time="2026-09-15T18:00:00",
                location="Mehrauli, New Delhi",
                latitude=28.5245,
                longitude=77.1855,
                estimated_cost=300.0,
                provider="Delhi Heritage Walk",
                external_reference="ACT-QUTUB-1530",
                status="SCHEDULED",
                sequence_order=4
            )
            db.add(act_item)

            din_item = ItineraryItem(
                itinerary_id=itin_delhi.id,
                item_type="RESTAURANT",
                title="Mughlai Dinner at Bukhara",
                description="Famous North Indian tandoori dining experience.",
                start_time="2026-09-15T19:30:00",
                end_time="2026-09-15T21:30:00",
                location="ITC Maurya, Chanakyapuri",
                latitude=28.5975,
                longitude=77.1735,
                estimated_cost=1500.0,
                provider="Bukhara Restaurant",
                external_reference="RES-BUK-1930",
                status="SCHEDULED",
                sequence_order=5
            )
            db.add(din_item)
            db.commit()

            db.add_all([
                Dependency(trip_id=delhi_trip.id, source_item_id=flt_item.id, dependent_item_id=taxi_item.id, dependency_type="SCHEDULE_AFTER", severity_if_broken="CRITICAL"),
                Dependency(trip_id=delhi_trip.id, source_item_id=taxi_item.id, dependent_item_id=hotel_item.id, dependency_type="CHECKIN_CHECKOUT", severity_if_broken="CRITICAL"),
                Dependency(trip_id=delhi_trip.id, source_item_id=hotel_item.id, dependent_item_id=act_item.id, dependency_type="LOCATION_TRANSFER", severity_if_broken="MEDIUM"),
                Dependency(trip_id=delhi_trip.id, source_item_id=act_item.id, dependent_item_id=din_item.id, dependency_type="SCHEDULE_AFTER", severity_if_broken="LOW")
            ])
            db.commit()

        print("[SEED] Database seeding complete! Demo credentials: demo@travelintel.ai / password123")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
