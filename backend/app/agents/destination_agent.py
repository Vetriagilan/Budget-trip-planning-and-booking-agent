import math
import re
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.models import Destination
from app.agents.tn_cities import TAMIL_NADU_COORDINATES, TN_CITY_ALIASES
from app.integrations.google_maps_provider import get_active_maps_provider, build_google_maps_directions_url

CITY_COORDINATES: Dict[str, Tuple[float, float]] = {
    **TAMIL_NADU_COORDINATES,
    "Horsley Hills": (13.6521, 78.3972),
    "Munnar": (10.0889, 77.0595),
    "Bangalore": (12.9716, 77.5946),
    "Bengaluru": (12.9716, 77.5946),
    "Nandi Hills": (13.3702, 77.6835),
    "Coorg": (12.3375, 75.8069),
    "Chikmagalur": (13.3161, 75.7720),
    "Mysore": (12.2958, 76.6394),
    "Gokarna": (14.5479, 74.3188),
    "Hampi": (15.3350, 76.4600),
    "Hyderabad": (17.3850, 78.4867),
    "Ananthagiri Hills": (17.3117, 77.8631),
    "Srisailam": (16.0736, 78.8686),
    "Kochi": (9.9312, 76.2673),
    "Alleppey": (9.4981, 76.3388),
    "Varkala": (8.7379, 76.7163),
    "Wayanad": (11.6854, 76.1320),
    "Tirupati": (13.6288, 79.4192),
    "Mangalore": (12.9141, 74.8560),
    "Visakhapatnam": (17.6868, 83.2185),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Lonavala": (18.7557, 73.4091),
    "Alibaug": (18.6414, 72.8722),
    "Mahabaleshwar": (17.9237, 73.6586),
    "Matheran": (18.9867, 73.2679),
    "Goa": (15.2993, 74.1240),
    "Ahmedabad": (23.0225, 72.5714),
    "Delhi": (28.6139, 77.2090),
    "Agra": (27.1767, 78.0081),
    "Rishikesh": (30.0869, 78.2676),
    "Jaipur": (26.9124, 75.7873),
    "Udaipur": (24.5854, 73.7125),
    "Shimla": (31.1048, 77.1734),
    "Manali": (32.2432, 77.1892),
    "Varanasi": (25.3176, 82.9739),
    "Kolkata": (22.5726, 88.3639),
    "Digha": (21.6266, 87.5074),
    "Shantiniketan": (23.6773, 87.6837),
    "Sundarbans": (21.9497, 88.9007),
    "Darjeeling": (27.0410, 88.2663),
    "Colombo": (6.9271, 79.8612),
    "Bangkok": (13.7563, 100.5018),
    "Singapore": (1.3521, 103.8198),
    "Bali": (-8.4095, 115.1889),
    "Dubai": (25.2048, 55.2708),
    "Kuala Lumpur": (3.1390, 101.6869),
    "Kathmandu": (27.7172, 85.3240),
}

_GEO_CACHE: Dict[str, Tuple[float, float]] = {}

STRONG_INTENT_TAGS = {
    "beach", "hill_station", "hills", "tea_gardens", "spirituality",
    "adventure", "party", "nightlife", "shopping", "luxury",
    "backwaters", "desert", "modern", "international", "palaces", "cafe"
}


def get_city_coords(city: str, fallback: Tuple[float, float] = (13.0827, 80.2707), use_remote_geocode: bool = True) -> Tuple[float, float]:
    if not city:
        return fallback
    clean = city.strip()
    low = clean.lower()

    if low in TN_CITY_ALIASES:
        canon = TN_CITY_ALIASES[low]
        if canon in CITY_COORDINATES:
            return CITY_COORDINATES[canon]

    title = clean.title()
    if title in CITY_COORDINATES:
        return CITY_COORDINATES[title]
    for key, coords in CITY_COORDINATES.items():
        if key.lower() == low:
            return coords
    for key, coords in CITY_COORDINATES.items():
        if key.lower() in low or low in key.lower():
            return coords

    if low in _GEO_CACHE:
        return _GEO_CACHE[low]

    if use_remote_geocode:
        provider = get_active_maps_provider()
        query = clean if "india" in low or "," in clean else f"{clean}, India"
        res = provider.geocode_place(query)
        if res and "latitude" in res and "longitude" in res:
            coords = (float(res["latitude"]), float(res["longitude"]))
            _GEO_CACHE[low] = coords
            return coords

    return fallback


def haversine_distance(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def get_destination_budget_tier(avg_cost_per_person: float) -> str:
    if avg_cost_per_person <= 2000:
        return "MICRO"
    if avg_cost_per_person <= 5500:
        return "BUDGET"
    if avg_cost_per_person <= 16000:
        return "MID_RANGE"
    return "LUXURY"


def _parse_days_from_duration(duration: str) -> int:
    m = re.search(r'(\d+)', str(duration or "1"))
    if m:
        return max(1, min(14, int(m.group(1))))
    return 1


def get_seasonal_weather(dest_name: str, tags: List[str]) -> Dict[str, Any]:
    tags_str = " ".join([t.lower() for t in tags])
    if any(k in tags_str for k in ["hill_station", "hills", "cool"]):
        return {
            "temp_celsius": 18,
            "condition": "Cool Mountain Breeze & Clear Skies",
            "rain_probability": 10,
            "season_rating": "EXCELLENT_SEASON",
            "weather_advice": "Ideal for ridge viewpoints, estate walks, and cozy café breaks."
        }
    if any(k in tags_str for k in ["beach", "backwaters", "coastal"]):
        return {
            "temp_celsius": 27,
            "condition": "Pleasant Coastal Breeze & Sunny",
            "rain_probability": 10,
            "season_rating": "BEST_SEASON",
            "weather_advice": "Great for coastal walks, boat rides, and sunset beach cafés."
        }
    if "desert" in tags_str:
        return {
            "temp_celsius": 29,
            "condition": "Warm Desert Sunshine & Clear Evening",
            "rain_probability": 2,
            "season_rating": "GREAT_SEASON",
            "weather_advice": "Schedule outdoor sightseeing early morning and desert safaris at sunset."
        }
    if "international" in tags_str:
        return {
            "temp_celsius": 29,
            "condition": "Tropical Sunny Skies",
            "rain_probability": 15,
            "season_rating": "GREAT_SEASON",
            "weather_advice": "Great weather for city landmarks, street markets, and waterfronts."
        }
    return {
        "temp_celsius": 25,
        "condition": "Clear & Pleasant Weather",
        "rain_probability": 10,
        "season_rating": "GOOD_SEASON",
        "weather_advice": "Favorable climate for heritage monuments, walking tours, and dining."
    }


def _build_places_payload(dest: Destination, traveler_count: int) -> List[Dict[str, Any]]:
    if dest.places:
        return [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "description": p.description,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "average_duration": p.average_duration,
                "estimated_cost": round(p.estimated_cost * max(traveler_count, 1), 0),
                "rating": p.rating,
                "tags": p.tags or []
            }
            for p in dest.places[:4]
        ]
    return [
        {
            "id": f"p-{dest.name.lower()}-1",
            "name": f"{dest.name} Signature Landmark Walk",
            "category": "ATTRACTION",
            "description": f"Discover the top scenic and cultural sights around {dest.name}.",
            "latitude": dest.latitude,
            "longitude": dest.longitude,
            "average_duration": 120,
            "estimated_cost": round(200.0 * max(traveler_count, 1), 0),
            "rating": 4.7,
            "tags": ["sightseeing"]
        }
    ]


def _estimate_total_cost(dest: Destination, road_distance_km: float, traveler_count: int, days: int) -> float:
    day_multiplier = 1.0 + max(0, days - 1) * 0.45
    base_per_person = dest.average_cost * day_multiplier
    if dest.destination_type != "INTERNATIONAL" and road_distance_km > 450 and base_per_person < 9000:
        base_per_person += min(4500.0, road_distance_km * 2.0)
    return round(base_per_person * max(traveler_count, 1), 0)


def recommend_destinations(
    db: Session,
    origin: str,
    budget: float,
    traveler_count: int,
    duration: str,
    preferences: List[str],
    trip_type: str = "DAY_TRIP",
    target_destination: Optional[str] = None,
    budget_tier: Optional[str] = None,
    origin_lat: Optional[float] = None,
    origin_lon: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """
    Prompt-optimized & budget-aware ranking:
    - Strictly filters/prioritizes destinations matching the user's ACTUAL prompt vibes
      (e.g., beach -> coastal places, hills -> hill stations, party/luxury -> Goa/Mumbai/Dubai/Bangkok).
    - Keeps Budget & Traveler Count front-and-center with sweet-spot scoring so
      ultra-cheap towns don't drown out true mid-range / luxury requests.
    - Respects real origin coordinates (including all Tamil Nadu cities & GPS).
    """
    origin_clean = (origin or "Chennai").strip()
    if origin_lat is not None and origin_lon is not None:
        origin_coords = (float(origin_lat), float(origin_lon))
    else:
        origin_coords = get_city_coords(origin_clean)

    all_destinations = db.query(Destination).all()
    if not all_destinations:
        return []

    days = _parse_days_from_duration(duration)
    is_day_trip = (trip_type in ["MICRO_TRIP", "DAY_TRIP"] and days <= 1 and not target_destination)
    wants_intl = (trip_type == "INTERNATIONAL") or ("international" in [p.lower() for p in (preferences or [])])

    clean_prefs = [p.lower() for p in (preferences or [])]
    strong_prefs = [p for p in clean_prefs if p in STRONG_INTENT_TAGS]
    per_person_budget = budget / max(traveler_count, 1)

    candidates = []

    for dest in all_destinations:
        if dest.name.lower() == origin_clean.lower() and not target_destination:
            continue

        is_intl = dest.destination_type == "INTERNATIONAL"
        is_explicit_target = bool(target_destination and dest.name.lower() == target_destination.lower())

        # If user asked for international, strongly filter to international destinations
        if wants_intl and not is_intl and not is_explicit_target:
            continue

        dest_coords = CITY_COORDINATES.get(dest.name, (dest.latitude, dest.longitude))
        straight_km = haversine_distance(origin_coords, dest_coords)
        road_km = round(straight_km * (1.0 if is_intl else 1.24), 1)

        if is_day_trip and road_km > 420 and not is_explicit_target:
            continue

        estimated_total = _estimate_total_cost(dest, road_km, traveler_count, days)
        fits_budget = estimated_total <= budget
        cost_ratio = estimated_total / max(budget, 1.0)
        dest_tier = get_destination_budget_tier(dest.average_cost)
        weather_info = get_seasonal_weather(dest.name, dest.tags or [])

        # Gather ALL searchable tags from destination + its curated places + description
        dest_tags = set(t.lower() for t in (dest.tags or []))
        place_tags = set()
        for p in dest.places or []:
            for pt in (p.tags or []):
                place_tags.add(pt.lower())
        desc_lower = (dest.description or "").lower()

        matched_dest_tags = []
        matched_place_only = []
        matched_strong = 0
        for pref in clean_prefs:
            if pref in dest_tags or any(pref in t or t in pref for t in dest_tags if len(t) > 3):
                matched_dest_tags.append(pref)
                if pref in strong_prefs:
                    matched_strong += 1
            elif pref in place_tags or (len(pref) >= 4 and pref in desc_lower):
                matched_place_only.append(pref)
                if pref in strong_prefs:
                    matched_strong += 1

        # --- PRIORITY 1: Prompt Vibe / Intent Match (0-46 pts) ---
        if clean_prefs:
            weighted_hits = len(matched_dest_tags) + 0.5 * len(matched_place_only)
            tag_score = min(46.0, (weighted_hits / max(len(clean_prefs), 1)) * 46.0)
        else:
            tag_score = 22.0

        # Strong penalty if user gave specific strong vibes (like beach / party / hill_station) and place matches NONE
        if strong_prefs and matched_strong == 0 and not is_explicit_target:
            tag_score -= 18.0

        # --- PRIORITY 2: Budget & Group Sweet-Spot Fit (0-36 pts) ---
        if fits_budget:
            if budget_tier in ("MID_RANGE", "LUXURY") or per_person_budget >= 8000:
                # Match the user's spending power! Don't let ₹900 day towns drown out ₹12k–₹50k holidays.
                if 0.30 <= cost_ratio <= 1.0:
                    cost_score = 36.0
                elif 0.15 <= cost_ratio < 0.30:
                    cost_score = 24.0
                else:
                    cost_score = 16.0
            else:
                cost_score = 36.0 if cost_ratio <= 0.90 else 32.0
        elif cost_ratio <= 1.2:
            cost_score = 18.0
        elif cost_ratio <= 1.5:
            cost_score = 8.0
        else:
            cost_score = 0.0

        # --- PRIORITY 3: Distance Feasibility (0-18 pts) ---
        if is_day_trip:
            dist_score = max(2.0, 18.0 - (road_km / 24.0))
        elif is_intl:
            dist_score = 16.0
        else:
            # Multi-day domestic trips shouldn't over-favor the closest town over the best match
            dist_score = 16.0 if road_km <= 800 else 13.0 if road_km <= 1800 else 10.0

        tier_boost = 5.0 if (budget_tier and dest_tier == budget_tier) else 0.0
        explicit_boost = 30.0 if is_explicit_target else 0.0
        total_score = min(99, max(25, int(tag_score + cost_score + dist_score + tier_boost + explicit_boost)))

        # Travel mode & Google Maps directions URL
        if is_intl:
            duration_min = max(120, int(round((road_km / 650.0) * 60)))
            travel_mode_str = f"Direct Flight (~{int(road_km)} km, {round(duration_min / 60, 1)} hrs)"
            gmaps_mode = "transit"
        elif road_km <= 200:
            duration_min = max(30, int(round((road_km / 52.0) * 60)))
            travel_mode_str = f"Drive / Bus (~{int(road_km)} km, {round(duration_min / 60, 1)} hrs)"
            gmaps_mode = "driving"
        elif road_km <= 550:
            duration_min = max(180, int(round((road_km / 60.0) * 60)))
            travel_mode_str = f"Train / AC Bus (~{int(road_km)} km, {round(duration_min / 60, 1)} hrs)"
            gmaps_mode = "driving"
        else:
            duration_min = max(100, int(round((road_km / 650.0) * 60)))
            travel_mode_str = f"Flight (~{int(road_km)} km, {round(duration_min / 60, 1)} hrs)"
            gmaps_mode = "transit"

        all_matched = matched_dest_tags + matched_place_only
        match_reasons = []
        if is_explicit_target:
            match_reasons.append(f"Exact match for requested destination: {dest.name}")
        if all_matched:
            match_reasons.append(f"Matches prompt vibes: {', '.join(all_matched[:4])}")
        if fits_budget:
            match_reasons.append(f"Fits budget for {traveler_count} pax ({days}d): ₹{int(estimated_total):,} / ₹{int(budget):,}")
        else:
            match_reasons.append(f"Over budget by ₹{int(estimated_total - budget):,} for {traveler_count} pax ({days}d)")
        match_reasons.append(f"{int(road_km)} km from {origin_clean}")

        gmaps_url = build_google_maps_directions_url(
            f"{origin_coords[0]},{origin_coords[1]}" if origin_lat is not None else origin_clean,
            f"{dest_coords[0]},{dest_coords[1]}",
            mode=gmaps_mode
        )

        candidates.append({
            "destination": {
                "id": dest.id,
                "name": dest.name,
                "country": dest.country,
                "state": dest.state,
                "description": dest.description,
                "latitude": dest_coords[0],
                "longitude": dest_coords[1],
                "destination_type": "NEARBY" if road_km <= 280 and not is_intl else dest.destination_type,
                "average_cost": dest.average_cost,
                "tags": dest.tags or [],
                "places": _build_places_payload(dest, traveler_count)
            },
            "match_score": total_score,
            "match_reasons": match_reasons,
            "estimated_travel_time": travel_mode_str,
            "estimated_total_cost": estimated_total,
            "distance_km": road_km,
            "duration_minutes": duration_min,
            "budget_tier": dest_tier,
            "fits_budget": fits_budget,
            "maps_directions_url": gmaps_url,
            "route_provider": "google_maps_link",
            "weather": weather_info,
            "_matched_strong": matched_strong,
            "_is_explicit": is_explicit_target,
        })

    # If user gave specific vibes (beach/hills/party/spiritual/etc.), prefer places that actually match them!
    if strong_prefs:
        strong_matches = [c for c in candidates if c["_matched_strong"] > 0 or c["_is_explicit"]]
        if len(strong_matches) >= 3:
            candidates = strong_matches

    if not candidates and is_day_trip:
        return recommend_destinations(
            db, origin=origin, budget=budget, traveler_count=traveler_count,
            duration=duration, preferences=preferences, trip_type="DOMESTIC",
            target_destination=target_destination, budget_tier=budget_tier,
            origin_lat=origin_lat, origin_lon=origin_lon
        )

    # Sort by: explicit target -> vibe relevance + budget fit (combined score)
    candidates.sort(
        key=lambda x: (1 if x["_is_explicit"] else 0, x["match_score"], 1 if x["fits_budget"] else 0),
        reverse=True
    )

    for c in candidates:
        c.pop("_matched_strong", None)
        c.pop("_is_explicit", None)

    return candidates[:8]
