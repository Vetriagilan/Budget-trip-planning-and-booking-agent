import math
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.models import Destination

# 1. Geographic Coordinates Database for Origins & Destinations
CITY_COORDINATES = {
    # Origins & Destinations
    "Chennai": (13.0827, 80.2707),
    "Mahabalipuram": (12.6269, 80.1927),
    "Kanchipuram": (12.8342, 79.7036),
    "Pondicherry": (11.9416, 79.8083),
    "Yelagiri": (12.5786, 78.6384),
    "Horsley Hills": (13.6521, 78.3972),
    "Ooty": (11.4102, 76.6950),
    "Munnar": (10.0889, 77.0595),
    "Bangalore": (12.9716, 77.5946),
    "Nandi Hills": (13.3702, 77.6835),
    "Coorg": (12.3375, 75.8069),
    "Chikmagalur": (13.3161, 75.7720),
    "Mysore": (12.2958, 76.6394),
    "Gokarna": (14.5479, 74.3188),
    "Mumbai": (19.0760, 72.8777),
    "Lonavala": (18.7557, 73.4091),
    "Alibaug": (18.6414, 72.8722),
    "Mahabaleshwar": (17.9237, 73.6586),
    "Matheran": (18.9867, 73.2679),
    "Goa": (15.2993, 74.1240),
    "Delhi": (28.6139, 77.2090),
    "Agra": (27.1767, 78.0081),
    "Rishikesh": (30.0869, 78.2676),
    "Jaipur": (26.9124, 75.7873),
    "Udaipur": (24.5854, 73.7125),
    "Shimla": (31.1048, 77.1734),
    "Manali": (32.2432, 77.1892),
    "Kolkata": (22.5726, 88.3639),
    "Digha": (21.6266, 87.5074),
    "Shantiniketan": (23.6773, 87.6837),
    "Sundarbans": (21.9497, 88.9007),
    "Darjeeling": (27.0410, 88.2663),
    "Hyderabad": (17.3850, 78.4867),
    "Ananthagiri Hills": (17.3117, 77.8631),
    "Srisailam": (16.0736, 78.8686),
    "Hampi": (15.3350, 76.4600),
    "Kochi": (9.9312, 76.2673),
    "Alleppey": (9.4981, 76.3388),
    "Varkala": (8.7379, 76.7163),
    "Wayand": (11.6854, 76.1320),
    "Ahmedabad": (23.0225, 72.5714),
    "Bangkok": (13.7563, 100.5018),
    "Dubai": (25.2048, 55.2708)
}

def haversine_distance(coord1, coord2) -> float:
    """Calculates geographical distance in kilometers between two lat/lon pairs."""
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    R = 6371.0 # Earth radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def get_seasonal_weather(dest_name: str, tags: List[str]) -> Dict[str, Any]:
    """Generates weather & climate intelligence based on destination geography and tags."""
    tags_str = " ".join([t.lower() for t in tags])
    
    if "hill_station" in tags_str or "hills" in tags_str:
        return {
            "temp_celsius": 18,
            "condition": "Cool Mountain Breeze & Clear Skies",
            "rain_probability": 10,
            "season_rating": "EXCELLENT_SEASON",
            "weather_advice": "Ideal temperature for hill walks, tea garden exploration, and outdoor photography."
        }
    elif "beach" in tags_str or "coastal" in tags_str:
        return {
            "temp_celsius": 27,
            "condition": "Pleasant Coastal Breeze & Sunny",
            "rain_probability": 5,
            "season_rating": "BEST_SEASON",
            "weather_advice": "Perfect weather for beach strolls, water activities, and sunset viewpoints."
        }
    elif "international" in tags_str:
        return {
            "temp_celsius": 29,
            "condition": "Tropical Sunny Skies",
            "rain_probability": 15,
            "season_rating": "GREAT_SEASON",
            "weather_advice": "Pleasant weather ideal for city tours, shopping markets, and sightseeing."
        }
    else:
        return {
            "temp_celsius": 25,
            "condition": "Clear & Pleasant Weather",
            "rain_probability": 10,
            "season_rating": "GOOD_SEASON",
            "weather_advice": "Favorable climate conditions for heritage walks and local sightseeing."
        }

def get_places_for_destination(dest_name: str, budget: float, traveler_count: int) -> List[Dict[str, Any]]:
    """Dynamically generates tailored places & points of interest based on destination and budget tier."""
    per_person = budget / max(traveler_count, 1)

    # Base place templates tailored by destination type
    if dest_name in ["Mahabalipuram", "Kanchipuram", "Agra", "Jaipur", "Udaipur", "Hampi", "Delhi"]:
        return [
            {
                "id": f"p-{dest_name.lower()}-1",
                "name": f"Historic {dest_name} Heritage Monument Complex",
                "category": "ATTRACTION",
                "description": f"Explore iconic architectural marvels and UNESCO heritage monuments of {dest_name}.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0],
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1],
                "average_duration": 120,
                "estimated_cost": 250.0 * traveler_count,
                "rating": 4.8,
                "tags": ["heritage", "monuments"]
            },
            {
                "id": f"p-{dest_name.lower()}-2",
                "name": f"Traditional Culinary Dining at {dest_name}",
                "category": "RESTAURANT",
                "description": f"Authentic regional dining experience serving local specialties of {dest_name}.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0] + 0.01,
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1] + 0.01,
                "average_duration": 75,
                "estimated_cost": (400.0 if per_person > 3000 else 200.0) * traveler_count,
                "rating": 4.6,
                "tags": ["food", "local"]
            },
            {
                "id": f"p-{dest_name.lower()}-3",
                "name": f"{dest_name} Cultural Bazaar & Handicrafts Market",
                "category": "ATTRACTION",
                "description": f"Vibrant local artisan market famous for handcrafted souvenirs and textiles.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0] - 0.01,
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1] - 0.01,
                "average_duration": 90,
                "estimated_cost": 100.0 * traveler_count,
                "rating": 4.5,
                "tags": ["shopping", "culture"]
            }
        ]
    elif dest_name in ["Ooty", "Munnar", "Coorg", "Chikmagalur", "Yelagiri", "Lonavala", "Shimla", "Manali", "Rishikesh", "Nandi Hills"]:
        return [
            {
                "id": f"p-{dest_name.lower()}-1",
                "name": f"{dest_name} Panoramic Valley Viewpoint & Nature Trail",
                "category": "ATTRACTION",
                "description": f"Breathtaking mountain vista and serene nature trail overlooking mist-clad hills.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0],
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1],
                "average_duration": 120,
                "estimated_cost": 100.0 * traveler_count,
                "rating": 4.8,
                "tags": ["nature", "scenic"]
            },
            {
                "id": f"p-{dest_name.lower()}-2",
                "name": f"Hilltop Estate Café at {dest_name}",
                "category": "RESTAURANT",
                "description": f"Cozy café surrounded by lush estates serving fresh local brews and snacks.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0] + 0.01,
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1] + 0.01,
                "average_duration": 60,
                "estimated_cost": 300.0 * traveler_count,
                "rating": 4.7,
                "tags": ["cafe", "view"]
            }
        ]
    else: # Beach or General Destination
        return [
            {
                "id": f"p-{dest_name.lower()}-1",
                "name": f"{dest_name} Sunset Promenade & Beach Boardwalk",
                "category": "ATTRACTION",
                "description": f"Scenic coastal boardwalk perfect for relaxing walks and sunset views.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0],
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1],
                "average_duration": 120,
                "estimated_cost": 0.0,
                "rating": 4.8,
                "tags": ["beach", "relax"]
            },
            {
                "id": f"p-{dest_name.lower()}-2",
                "name": f"Seafood & Local Speciality Shack in {dest_name}",
                "category": "RESTAURANT",
                "description": f"Fresh seaside dining experience featuring local catches and refreshing drinks.",
                "latitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[0] + 0.01,
                "longitude": CITY_COORDINATES.get(dest_name, (13.0, 80.0))[1] + 0.01,
                "average_duration": 90,
                "estimated_cost": 400.0 * traveler_count,
                "rating": 4.6,
                "tags": ["food", "beach"]
            }
        ]

def recommend_destinations(
    db: Session,
    origin: str,
    budget: float,
    traveler_count: int,
    duration: str,
    preferences: List[str],
    trip_type: str = "DAY_TRIP"
) -> List[Dict[str, Any]]:
    """
    Dynamically discovers and ranks candidate destinations based on:
    1. Exact geographical distance from ANY typed origin city.
    2. Total travel budget vs estimated costs.
    3. Weather & seasonal climate intelligence.
    4. Semantic preference tag matching.
    """
    origin_clean = (origin or "Chennai").strip().title()
    # Find origin coordinates (default to Chennai if unknown)
    origin_coords = CITY_COORDINATES.get(origin_clean)
    if not origin_coords:
        # Check partial match
        for city_key, coords in CITY_COORDINATES.items():
            if city_key.lower() in origin_clean.lower() or origin_clean.lower() in city_key.lower():
                origin_coords = coords
                origin_clean = city_key
                break
    if not origin_coords:
        origin_coords = CITY_COORDINATES["Chennai"]

    all_destinations = db.query(Destination).all()
    if not all_destinations:
        return []

    per_person_budget = budget / max(traveler_count, 1)
    recommendations = []

    for dest in all_destinations:
        # Exclude origin as destination
        if dest.name.lower() == origin_clean.lower():
            continue

        dest_coords = CITY_COORDINATES.get(dest.name, (dest.latitude, dest.longitude))
        
        # Calculate real geographical distance in km!
        distance_km = haversine_distance(origin_coords, dest_coords)

        # Determine travel feasibility based on distance & duration
        is_day_trip = trip_type in ["MICRO_TRIP", "DAY_TRIP"] or "1 day" in duration.lower() or "6 hours" in duration.lower()
        
        # Micro/Day trips MUST be within ~320 km
        if is_day_trip and distance_km > 320:
            continue

        # Calculate estimated total cost
        estimated_total = dest.average_cost * traveler_count
        cost_ratio = estimated_total / max(budget, 1.0)

        # Weather & Climate Intelligence
        weather_info = get_seasonal_weather(dest.name, dest.tags or [])

        # Tag overlap scoring
        dest_tags = [t.lower() for t in (dest.tags or [])]
        matched_tags = []
        for pref in preferences:
            pref_lower = pref.lower()
            if pref_lower in dest_tags or any(pref_lower in t for t in dest_tags):
                matched_tags.append(pref)

        tag_score = (len(matched_tags) / max(len(preferences), 1)) * 30.0

        # Distance Score (Reward closer destinations for day trips, balanced for longer trips)
        if is_day_trip:
            dist_score = max(0.0, 35.0 - (distance_km / 10.0))
        else:
            dist_score = 25.0

        # Cost Score
        if cost_ratio <= 1.0:
            cost_score = 35.0
        elif cost_ratio <= 1.3:
            cost_score = 20.0
        else:
            cost_score = 5.0

        total_score = min(98, max(55, int(tag_score + dist_score + cost_score)))

        # Dynamic match reasons
        match_reasons = []
        if distance_km <= 150:
            travel_mode_str = f"🚗 Express Drive (~{int(distance_km)} km, {round(distance_km/60, 1)} hrs from {origin_clean})"
            match_reasons.append(f"✓ Short micro-travel distance: {int(distance_km)} km from {origin_clean}")
        elif distance_km <= 400:
            travel_mode_str = f"🚆 Train / Drive (~{int(distance_km)} km, {round(distance_km/70, 1)} hrs from {origin_clean})"
            match_reasons.append(f"✓ Convenient weekend distance: {int(distance_km)} km from {origin_clean}")
        else:
            travel_mode_str = f"✈️ Direct Flight (~{int(distance_km)} km, {round(distance_km/500, 1)} hrs from {origin_clean})"
            match_reasons.append(f"✓ Top getaway reachable from {origin_clean} ({int(distance_km)} km)")

        if cost_ratio <= 1.0:
            match_reasons.append(f"✓ Fits within budget: Est. ₹{int(estimated_total):,} vs ₹{int(budget):,} budget")
        else:
            match_reasons.append(f"⚠ Est. ₹{int(estimated_total):,} (Slightly above ₹{int(budget):,} budget)")

        match_reasons.append(f"🌤 Weather: {weather_info['condition']} ({weather_info['temp_celsius']}°C)")
        
        for tag in matched_tags:
            match_reasons.append(f"✓ Matches '{tag}' preference")

        # Dynamic Places matching destination & budget
        dynamic_places = get_places_for_destination(dest.name, budget, traveler_count)

        recommendations.append({
            "destination": {
                "id": dest.id,
                "name": dest.name,
                "country": dest.country,
                "state": dest.state,
                "description": dest.description,
                "latitude": dest_coords[0],
                "longitude": dest_coords[1],
                "destination_type": "NEARBY" if distance_km <= 250 else dest.destination_type,
                "average_cost": dest.average_cost,
                "tags": dest.tags,
                "places": dynamic_places
            },
            "match_score": total_score,
            "match_reasons": match_reasons,
            "estimated_travel_time": travel_mode_str,
            "estimated_total_cost": estimated_total,
            "distance_km": round(distance_km, 1),
            "weather": weather_info
        })

    # Sort by match score descending
    recommendations.sort(key=lambda x: x["match_score"], reverse=True)

    # Return top 4-6 diverse recommendations
    return recommendations[:6]
