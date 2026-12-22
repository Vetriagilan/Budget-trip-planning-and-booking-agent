import math
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.models import Destination
from app.agents.destination_agent import get_city_coords, haversine_distance
from app.integrations.google_maps_provider import get_active_maps_provider, SmartFallbackMapsProvider

INTL_DESTINATIONS = {"bangkok", "dubai", "singapore", "bali", "colombo", "kuala lumpur", "kathmandu"}


def _parse_date(date_str: str) -> datetime:
    try:
        return datetime.strptime(date_str[:10], "%Y-%m-%d")
    except Exception:
        return datetime(2026, 9, 12)


def _determine_budget_tier(budget: float, traveler_count: int, days: int) -> str:
    pppd = budget / max(traveler_count, 1) / max(days, 1)
    if pppd <= 1500:
        return "MICRO"
    if pppd <= 3500:
        return "BUDGET"
    if pppd <= 8500:
        return "MID_RANGE"
    return "LUXURY"


def _select_transport(origin: str, destination: str, distance_km: float, tier: str, is_intl: bool) -> Dict[str, Any]:
    if is_intl:
        airline = "Singapore Airlines" if tier == "LUXURY" else "IndiGo International" if tier == "MID_RANGE" else "AirAsia / Scoot"
        cost_pp = 14000.0 if tier == "LUXURY" else 9500.0 if tier == "MID_RANGE" else 6800.0
        hours = max(2, min(6, round(distance_km / 650)))
        return {
            "item_type": "FLIGHT",
            "title": f"Flight from {origin} to {destination}",
            "description": f"Direct international flight ({airline}) · ~{int(distance_km)} km.",
            "provider": airline,
            "ref": f"INTL-{destination[:3].upper()}1",
            "cost_pp": cost_pp,
            "hours": hours,
            "hub_suffix": "International Airport"
        }

    if distance_km <= 180:
        if tier == "LUXURY":
            return {"item_type": "TAXI", "title": f"Private Chauffeur SUV: {origin} to {destination}", "description": f"Door-to-door scenic drive (~{int(distance_km)} km).", "provider": "Savaari Premium Fleet", "ref": "SUV-EXP-0630", "cost_pp": 900.0, "hours": max(2, round(distance_km / 60)), "hub_suffix": "Central Pickup Point"}
        if tier == "MID_RANGE":
            return {"item_type": "TAXI", "title": f"AC Sedan Road Trip: {origin} to {destination}", "description": f"Comfortable highway drive (~{int(distance_km)} km).", "provider": "Uber Intercity", "ref": "CAB-IC-0630", "cost_pp": 550.0, "hours": max(2, round(distance_km / 58)), "hub_suffix": "Highway Gateway"}
        return {"item_type": "BUS", "title": f"Express Intercity Bus: {origin} to {destination}", "description": f"Budget-friendly express coach (~{int(distance_km)} km).", "provider": "State Express Transport", "ref": "BUS-EXP-0630", "cost_pp": 220.0, "hours": max(2, round(distance_km / 50)), "hub_suffix": "Bus Stand"}

    if distance_km <= 550:
        if tier == "LUXURY":
            return {"item_type": "FLIGHT", "title": f"Short-Haul Flight: {origin} to {destination}", "description": f"Fast morning flight (~{int(distance_km)} km).", "provider": "Vistara / Air India", "ref": "AI-502", "cost_pp": 4200.0, "hours": 2, "hub_suffix": "Airport"}
        if tier == "MID_RANGE":
            return {"item_type": "TRAIN", "title": f"Vande Bharat / AC Chair Car: {origin} to {destination}", "description": f"Fast scenic rail journey (~{int(distance_km)} km).", "provider": "Indian Railways", "ref": "VB-20601", "cost_pp": 1200.0, "hours": max(3, round(distance_km / 75)), "hub_suffix": "Railway Junction"}
        return {"item_type": "BUS", "title": f"AC Sleeper / Express Bus: {origin} to {destination}", "description": f"Economical overnight/morning coach (~{int(distance_km)} km).", "provider": "KSRTC / RedBus Fleet", "ref": "BUS-AC-0600", "cost_pp": 550.0, "hours": max(4, round(distance_km / 60)), "hub_suffix": "Central Bus Terminal"}

    # Long domestic distance (> 550 km)
    if tier in ("MICRO", "BUDGET"):
        return {"item_type": "TRAIN", "title": f"Superfast Express Train: {origin} to {destination}", "description": f"Budget long-distance rail (~{int(distance_km)} km).", "provider": "Indian Railways", "ref": "EXP-12621", "cost_pp": 1100.0, "hours": 5, "hub_suffix": "Central Railway Station"}
    airline = "Air India" if tier == "LUXURY" else "IndiGo"
    cost_pp = 5800.0 if tier == "LUXURY" else 3900.0
    return {"item_type": "FLIGHT", "title": f"Flight {'AI-502' if tier == 'LUXURY' else '6E-214'} from {origin} to {destination}", "description": f"Non-stop morning flight ({airline}) · ~{int(distance_km)} km.", "provider": airline, "ref": "AI-502" if tier == "LUXURY" else "6E-214", "cost_pp": cost_pp, "hours": 3, "hub_suffix": "Airport"}


def _stay_profile(destination: str, tier: str) -> Dict[str, Any]:
    if tier == "MICRO":
        return {"name": f"Zostel / Backpacker Hostel {destination}", "desc": "Clean dorm/shared room with social lounge and WiFi.", "cost_per_night": 750.0}
    if tier == "BUDGET":
        return {"name": f"Comfort Lodge & Homestay {destination}", "desc": "Private AC room near city center with local breakfast.", "cost_per_night": 1600.0}
    if tier == "MID_RANGE":
        return {"name": f"Heritage Boutique Hotel {destination}", "desc": "3-star boutique property with breakfast and courtyard.", "cost_per_night": 3400.0}
    return {"name": f"The Grand Luxury Resort {destination}", "desc": "5-star suite with spa, pool, breakfast & concierge.", "cost_per_night": 7500.0}


def _cost_scale_for_tier(tier: str) -> float:
    return {"MICRO": 0.65, "BUDGET": 0.85, "MID_RANGE": 1.0, "LUXURY": 1.45}.get(tier, 1.0)


def _fallback_places(destination: str, lat: float, lon: float) -> List[Dict[str, Any]]:
    return [
        {"name": f"{destination} Heritage Quarter Walk", "category": "ATTRACTION", "description": f"Explore iconic landmarks and historic architecture in {destination}.", "latitude": lat + 0.008, "longitude": lon - 0.006, "average_duration": 120, "estimated_cost": 150.0},
        {"name": f"{destination} Scenic Viewpoint & Sunset Park", "category": "ATTRACTION", "description": f"Tranquil spot beloved for panoramas, photos, and evening breeze.", "latitude": lat + 0.014, "longitude": lon + 0.012, "average_duration": 90, "estimated_cost": 50.0},
        {"name": f"{destination} Cultural Museum & Gallery", "category": "ATTRACTION", "description": f"Discover local history, crafts, and regional storytelling.", "latitude": lat - 0.010, "longitude": lon + 0.005, "average_duration": 90, "estimated_cost": 120.0},
        {"name": f"{destination} Botanical Gardens & Nature Trail", "category": "ATTRACTION", "description": f"Peaceful morning walk through lush gardens and shaded paths.", "latitude": lat + 0.018, "longitude": lon - 0.012, "average_duration": 100, "estimated_cost": 60.0},
        {"name": f"{destination} Artisan Market & Bazaar", "category": "ATTRACTION", "description": f"Browse local textiles, handmade souvenirs, and lively lanes.", "latitude": lat - 0.014, "longitude": lon - 0.010, "average_duration": 90, "estimated_cost": 0.0},
        {"name": f"{destination} Waterfront / Promenade Stroll", "category": "ATTRACTION", "description": f"Relaxing evening stroll capturing golden-hour views.", "latitude": lat + 0.005, "longitude": lon + 0.019, "average_duration": 90, "estimated_cost": 0.0},
        {"name": f"{destination} Day Excursion & Hidden Lookout", "category": "ATTRACTION", "description": f"Offbeat neighbourhood lookout just outside central {destination}.", "latitude": lat - 0.022, "longitude": lon + 0.016, "average_duration": 120, "estimated_cost": 200.0},
        {"name": f"{destination} Local Culinary Kitchen", "category": "RESTAURANT", "description": f"Popular regional restaurant serving signature dishes of {destination}.", "latitude": lat - 0.005, "longitude": lon + 0.007, "average_duration": 75, "estimated_cost": 350.0},
        {"name": f"{destination} Café Lane & Roastery", "category": "RESTAURANT", "description": f"Cozy artisan café serving fresh brews, pastries, and light meals.", "latitude": lat - 0.011, "longitude": lon - 0.009, "average_duration": 60, "estimated_cost": 280.0},
        {"name": f"{destination} Street Food Tasting Walk", "category": "RESTAURANT", "description": f"Guided evening tasting of beloved local snacks and desserts.", "latitude": lat + 0.004, "longitude": lon - 0.014, "average_duration": 75, "estimated_cost": 250.0},
        {"name": f"{destination} Rooftop Courtyard Dining", "category": "RESTAURANT", "description": f"Atmospheric terrace dining with skyline views and regional specials.", "latitude": lat + 0.011, "longitude": lon + 0.004, "average_duration": 90, "estimated_cost": 550.0},
        {"name": f"{destination} Heritage Tea House & Bakery", "category": "RESTAURANT", "description": f"Relaxed afternoon stop for traditional teas and local savouries.", "latitude": lat - 0.008, "longitude": lon - 0.015, "average_duration": 60, "estimated_cost": 240.0},
    ]


def _pick_unique(primary_pool: List[Dict[str, Any]], fallback_pool: List[Dict[str, Any]], used_names: set, default_cat: str) -> Dict[str, Any]:
    for p in primary_pool:
        key = p["name"].strip().lower()
        if key not in used_names:
            used_names.add(key)
            return p
    for p in fallback_pool:
        if p["category"] == default_cat:
            key = p["name"].strip().lower()
            if key not in used_names:
                used_names.add(key)
                return p
    # Absolute last-resort unique item (even for 10+ day trips)
    idx = len(used_names) + 1
    item = {
        "name": f"Hidden Gems Exploration #{idx}",
        "category": default_cat,
        "description": "Flexible curated stop tailored to your pace and mood.",
        "latitude": primary_pool[0]["latitude"] + (0.007 * (idx % 5)),
        "longitude": primary_pool[0]["longitude"] - (0.006 * (idx % 4)),
        "average_duration": 75,
        "estimated_cost": 200.0
    }
    used_names.add(item["name"].lower())
    return item


def _round_up_budget(amount: float) -> float:
    if amount <= 2500:
        return float(math.ceil(amount / 100.0) * 100)
    return float(math.ceil(amount / 500.0) * 500)


def _resolve_route_metrics(
    origin_name: str,
    dest_name: str,
    origin_coords: Tuple[float, float],
    dest_coords: Tuple[float, float],
    is_intl: bool,
    use_live_maps: bool = True,
) -> Dict[str, Any]:
    straight_km = haversine_distance(origin_coords, dest_coords)
    if is_intl:
        dist_km = round(straight_km, 1)
        dur_min = max(120, int(round((dist_km / 650.0) * 60)))
        return {"distance_km": dist_km, "duration_minutes": dur_min, "provider": "air_estimate"}

    if use_live_maps:
        provider = get_active_maps_provider()
        try:
            if hasattr(provider, "api_key"):  # Google Maps Platform
                res = provider.get_travel_time(
                    f"{origin_coords[0]},{origin_coords[1]}",
                    f"{dest_coords[0]},{dest_coords[1]}",
                    mode="driving"
                )
            else:
                res = provider.get_route_by_coords(origin_coords, dest_coords, mode="driving")
            if res and res.get("distance_km"):
                return {
                    "distance_km": float(res["distance_km"]),
                    "duration_minutes": int(res["duration_minutes"]),
                    "provider": res.get("provider", "google_maps"),
                }
        except Exception:
            pass

    road_km = round(straight_km * 1.24, 1)
    dur_min = max(25, int(round((road_km / (52.0 if road_km <= 220 else 60.0)) * 60)))
    return {"distance_km": road_km, "duration_minutes": dur_min, "provider": "estimated_road"}


def generate_itinerary_plan(
    origin: str,
    destination: str,
    start_date: str,
    end_date: str,
    traveler_count: int,
    budget: float,
    trip_type: str,
    primary_goal: str,
    db: Optional[Session] = None,
    origin_lat: Optional[float] = None,
    origin_lon: Optional[float] = None,
    use_live_maps: bool = True,
) -> Dict[str, Any]:
    """
    Catalog-driven, multi-destination, multi-budget itinerary generator.
    Prioritizes budget & traveler count, resolves real origin/destination
    locations via Google Maps (or OSM fallback), schedules departure/arrival
    times from actual road/flight travel duration, and prevents repeating places.
    """
    origin_clean = (origin or "Chennai").strip()
    dest_clean = (destination or "Pondicherry").strip()
    traveler_count = max(1, int(traveler_count or 1))
    budget = max(500.0, float(budget or 3000.0))

    start_dt = _parse_date(start_date)
    end_dt = _parse_date(end_date)
    raw_days = (end_dt - start_dt).days + 1
    duration_days = max(1, min(7, raw_days if raw_days >= 1 else 1))

    if origin_lat is not None and origin_lon is not None:
        origin_coords = (float(origin_lat), float(origin_lon))
    else:
        origin_coords = get_city_coords(origin_clean, use_remote_geocode=use_live_maps)

    dest_coords: Tuple[float, float] = get_city_coords(
        dest_clean,
        fallback=(origin_coords[0] + 0.9, origin_coords[1] + 0.4),
        use_remote_geocode=use_live_maps
    )
    is_intl = (trip_type == "INTERNATIONAL") or (dest_clean.lower() in INTL_DESTINATIONS)

    places_pool: List[Dict[str, Any]] = []
    if db is not None:
        dest_obj = db.query(Destination).filter(Destination.name.ilike(dest_clean)).first()
        if dest_obj:
            dest_coords = (dest_obj.latitude, dest_obj.longitude)
            is_intl = is_intl or (dest_obj.destination_type == "INTERNATIONAL")
            for p in dest_obj.places:
                places_pool.append({
                    "name": p.name,
                    "category": p.category,
                    "description": p.description or f"Curated stop in {dest_clean}.",
                    "latitude": p.latitude,
                    "longitude": p.longitude,
                    "average_duration": p.average_duration or 90,
                    "estimated_cost": float(p.estimated_cost or 0.0)
                })

    fallback_pool = _fallback_places(dest_clean, dest_coords[0], dest_coords[1])
    if not places_pool:
        places_pool = fallback_pool

    route = _resolve_route_metrics(origin_clean, dest_clean, origin_coords, dest_coords, is_intl, use_live_maps=use_live_maps)
    distance_km = route["distance_km"]
    road_duration_min = route["duration_minutes"]
    route_provider = route["provider"]

    tier = _determine_budget_tier(budget, traveler_count, duration_days)
    cost_scale = _cost_scale_for_tier(tier)
    transport = _select_transport(origin_clean, dest_clean, distance_km, tier, is_intl)
    # Override transport duration using real Maps route travel time for road trips!
    if transport["item_type"] in ("BUS", "TAXI") and not is_intl:
        transport["hours"] = max(1, int(math.ceil(road_duration_min / 60.0)))
    elif transport["item_type"] == "TRAIN":
        transport["hours"] = max(2, int(round((road_duration_min * 0.85) / 60.0)))
    else:
        transport["hours"] = max(2, int(round((distance_km / 650.0))))

    attractions = [p for p in places_pool if p["category"] == "ATTRACTION"] or [p for p in fallback_pool if p["category"] == "ATTRACTION"]
    restaurants = [p for p in places_pool if p["category"] == "RESTAURANT"] or [p for p in fallback_pool if p["category"] == "RESTAURANT"]
    used_place_names = set()

    items: List[Dict[str, Any]] = []
    dependencies: List[Dict[str, Any]] = []

    def add_item(item_type, title, desc, start_iso, end_iso, location, lat, lon, est_cost, provider, ref):
        item_id = str(uuid.uuid4())
        items.append({
            "id": item_id,
            "item_type": item_type,
            "title": title,
            "description": desc,
            "start_time": start_iso,
            "end_time": end_iso,
            "location": location,
            "latitude": round(lat, 5),
            "longitude": round(lon, 5),
            "estimated_cost": round(est_cost, 0),
            "provider": provider,
            "external_reference": ref,
            "status": "SCHEDULED",
            "sequence_order": len(items) + 1
        })
        return item_id

    def link(src_id, dst_id, dep_type="SCHEDULE_AFTER", severity="MEDIUM"):
        dependencies.append({
            "source_item_id": src_id,
            "dependent_item_id": dst_id,
            "dependency_type": dep_type,
            "severity_if_broken": severity
        })

    # --- 1. OUTBOUND TRANSPORT (scheduled dynamically from actual route duration) ---
    dep_hour = 5 if transport["hours"] >= 7 else 6 if transport["item_type"] in ("BUS", "TAXI") else 7
    actual_arr_min = dep_hour * 60 + 30 + (road_duration_min if transport["item_type"] in ("BUS", "TAXI") and not is_intl else transport["hours"] * 60)
    arr_hour = min(19, actual_arr_min // 60)
    arr_min = actual_arr_min % 60
    d0 = start_dt.strftime("%Y-%m-%d")
    outbound_id = add_item(
        transport["item_type"],
        transport["title"],
        f"{transport['description']} ({tier.replace('_', ' ').title()} · ~{round(road_duration_min / 60, 1)}h via {route_provider.replace('_', ' ')})",
        f"{d0}T{dep_hour:02d}:30:00",
        f"{d0}T{arr_hour:02d}:{arr_min:02d}:00",
        f"{origin_clean} {transport['hub_suffix']}",
        origin_coords[0], origin_coords[1],
        transport["cost_pp"] * traveler_count,
        transport["provider"],
        transport["ref"]
    )
    prev_id = outbound_id

    # --- 2. ARRIVAL TRANSFER & STAY (Multi-day or Flight/Train trips) ---
    needs_hotel = duration_days >= 2 or is_intl
    if transport["item_type"] in ("FLIGHT", "TRAIN") or needs_hotel:
        t_start = min(15, arr_hour)
        transfer_cost = (250.0 if tier == "MICRO" else 500.0 if tier == "BUDGET" else 850.0 if tier == "MID_RANGE" else 1600.0)
        transfer_id = add_item(
            "TAXI",
            f"Arrival Transfer to Central {dest_clean}",
            f"Pre-booked {'auto / shuttle' if tier == 'MICRO' else 'AC cab'} from {dest_clean} {transport['hub_suffix']}.",
            f"{d0}T{t_start:02d}:45:00",
            f"{d0}T{min(23, t_start + 1):02d}:30:00",
            f"{dest_clean} {transport['hub_suffix']}",
            dest_coords[0] + 0.012, dest_coords[1] - 0.01,
            transfer_cost,
            "Local Fleet / Uber" if tier != "MICRO" else "City Shuttle / Auto",
            f"TAX-{dest_clean[:3].upper()}-{t_start:02d}45"
        )
        link(prev_id, transfer_id, "SCHEDULE_AFTER", "CRITICAL")
        prev_id = transfer_id

    if needs_hotel:
        stay = _stay_profile(dest_clean, tier)
        rooms = max(1, (traveler_count + 1) // 2)
        nights = max(1, duration_days - 1)
        h_start = min(16, arr_hour + 1)
        checkout_day = end_dt.strftime("%Y-%m-%d")
        hotel_id = add_item(
            "HOTEL",
            f"Check-in at {stay['name']}",
            f"{stay['desc']} ({nights} night{'s' if nights > 1 else ''}, {rooms} room{'s' if rooms > 1 else ''})",
            f"{d0}T{h_start:02d}:00:00",
            f"{checkout_day}T11:00:00",
            f"Central {dest_clean}",
            dest_coords[0], dest_coords[1],
            stay["cost_per_night"] * nights * rooms,
            stay["name"],
            f"HTL-{dest_clean[:3].upper()}-{start_dt.year}"
        )
        link(prev_id, hotel_id, "CHECKIN_CHECKOUT", "CRITICAL")
        prev_id = hotel_id

    # --- 3. DAY-BY-DAY ATTRACTIONS & DINING (strictly unique per trip) ---
    for day_offset in range(duration_days):
        day_str = (start_dt + timedelta(days=day_offset)).strftime("%Y-%m-%d")

        if day_offset == 0:
            a1 = _pick_unique(attractions, fallback_pool, used_place_names, "ATTRACTION")
            a1_start = min(16, arr_hour + 2) if needs_hotel else min(12, arr_hour + 1)
            a1_end = min(19, a1_start + 2)
            a1_id = add_item(
                "ACTIVITY",
                a1["name"],
                a1["description"],
                f"{day_str}T{a1_start:02d}:00:00",
                f"{day_str}T{a1_end:02d}:00:00",
                f"{dest_clean}",
                a1["latitude"], a1["longitude"],
                a1["estimated_cost"] * traveler_count * cost_scale,
                f"{dest_clean} Local Guide",
                f"ACT-{dest_clean[:3].upper()}-D1"
            )
            link(prev_id, a1_id, "LOCATION_TRANSFER", "MEDIUM")
            prev_id = a1_id

            r1 = _pick_unique(restaurants, fallback_pool, used_place_names, "RESTAURANT")
            r1_start = 19 if needs_hotel else min(14, a1_end + 1)
            r1_id = add_item(
                "RESTAURANT",
                r1["name"],
                r1["description"],
                f"{day_str}T{r1_start:02d}:00:00",
                f"{day_str}T{min(22, r1_start + 2):02d}:00:00",
                f"{dest_clean}",
                r1["latitude"], r1["longitude"],
                max(150.0, r1["estimated_cost"]) * traveler_count * cost_scale,
                r1["name"],
                f"RES-{dest_clean[:3].upper()}-D1"
            )
            link(prev_id, r1_id, "SCHEDULE_AFTER", "LOW")
            prev_id = r1_id

            if duration_days == 1:
                a2 = _pick_unique(attractions, fallback_pool, used_place_names, "ATTRACTION")
                a2_id = add_item(
                    "ACTIVITY",
                    a2["name"],
                    a2["description"],
                    f"{day_str}T15:30:00",
                    f"{day_str}T17:45:00",
                    f"{dest_clean}",
                    a2["latitude"], a2["longitude"],
                    a2["estimated_cost"] * traveler_count * cost_scale,
                    f"{dest_clean} Experiences",
                    f"ACT-{dest_clean[:3].upper()}-PM"
                )
                link(prev_id, a2_id, "LOCATION_TRANSFER", "MEDIUM")
                prev_id = a2_id
        else:
            a_m = _pick_unique(attractions, fallback_pool, used_place_names, "ATTRACTION")
            am_id = add_item(
                "ACTIVITY",
                f"Day {day_offset + 1}: {a_m['name']}",
                a_m["description"],
                f"{day_str}T09:30:00",
                f"{day_str}T12:00:00",
                f"{dest_clean}",
                a_m["latitude"], a_m["longitude"],
                a_m["estimated_cost"] * traveler_count * cost_scale,
                f"{dest_clean} Tours",
                f"ACT-{dest_clean[:3].upper()}-D{day_offset + 1}A"
            )
            link(prev_id, am_id, "SCHEDULE_AFTER", "MEDIUM")
            prev_id = am_id

            r_d = _pick_unique(restaurants, fallback_pool, used_place_names, "RESTAURANT")
            rd_id = add_item(
                "RESTAURANT",
                f"Day {day_offset + 1} Dining: {r_d['name']}",
                r_d["description"],
                f"{day_str}T12:45:00",
                f"{day_str}T14:00:00",
                f"{dest_clean}",
                r_d["latitude"], r_d["longitude"],
                max(150.0, r_d["estimated_cost"]) * traveler_count * cost_scale,
                r_d["name"],
                f"RES-{dest_clean[:3].upper()}-D{day_offset + 1}"
            )
            link(prev_id, rd_id, "SCHEDULE_AFTER", "LOW")
            prev_id = rd_id

            a_p = _pick_unique(attractions, fallback_pool, used_place_names, "ATTRACTION")
            ap_id = add_item(
                "ACTIVITY",
                f"Day {day_offset + 1}: {a_p['name']}",
                a_p["description"],
                f"{day_str}T14:45:00",
                f"{day_str}T17:00:00",
                f"{dest_clean}",
                a_p["latitude"], a_p["longitude"],
                a_p["estimated_cost"] * traveler_count * cost_scale,
                f"{dest_clean} Tours",
                f"ACT-{dest_clean[:3].upper()}-D{day_offset + 1}B"
            )
            link(prev_id, ap_id, "LOCATION_TRANSFER", "LOW")
            prev_id = ap_id

    # --- 4. RETURN JOURNEY ---
    ret_day = end_dt.strftime("%Y-%m-%d")
    ret_start = 18
    ret_end = min(23, ret_start + max(1, int(transport["hours"])))
    ret_id = add_item(
        transport["item_type"],
        f"Return Journey from {dest_clean} to {origin_clean}",
        f"Return {transport['item_type'].lower()} back to {origin_clean} ({transport['provider']}).",
        f"{ret_day}T{ret_start:02d}:30:00",
        f"{ret_day}T{ret_end:02d}:30:00",
        f"{dest_clean} {transport['hub_suffix']}",
        dest_coords[0] - 0.008, dest_coords[1] + 0.008,
        transport["cost_pp"] * traveler_count * (0.85 if duration_days == 1 else 1.0),
        transport["provider"],
        f"RET-{transport['ref']}"
    )
    link(prev_id, ret_id, "SCHEDULE_AFTER", "CRITICAL")

    total_cost = round(sum(i["estimated_cost"] for i in items), 0)

    return {
        "total_estimated_cost": total_cost,
        "budget_tier": tier,
        "distance_km": round(distance_km, 1),
        "duration_minutes": road_duration_min,
        "route_provider": route_provider,
        "duration_days": duration_days,
        "items": items,
        "dependencies": dependencies
    }


def check_budget_feasibility(
    origin: str,
    destination: str,
    start_date: str,
    end_date: str,
    traveler_count: int,
    budget: float,
    trip_type: str = "DAY_TRIP",
    db: Optional[Session] = None,
    origin_lat: Optional[float] = None,
    origin_lon: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Checks whether the user's budget covers the requested destination, days & travelers.
    If insufficient:
      - Calculates `suggested_days` (max days that fit within user budget).
      - Calculates `raised_budget` needed to keep ALL requested days & members.
    """
    start_dt = _parse_date(start_date)
    end_dt = _parse_date(end_date)
    requested_days = max(1, min(7, (end_dt - start_dt).days + 1))
    traveler_count = max(1, int(traveler_count or 1))
    budget = max(500.0, float(budget or 1000.0))

    plan = generate_itinerary_plan(
        origin=origin, destination=destination,
        start_date=start_date, end_date=end_date,
        traveler_count=traveler_count, budget=budget,
        trip_type=trip_type, primary_goal="budget check",
        db=db, origin_lat=origin_lat, origin_lon=origin_lon,
        use_live_maps=True
    )
    est_cost = float(plan["total_estimated_cost"])
    shortfall = max(0.0, round(est_cost - budget, 0))
    is_feasible = est_cost <= budget

    suggested_days = None
    suggested_days_cost = None
    suggested_end_date = None

    if not is_feasible and requested_days > 1:
        # Try reducing days from requested_days-1 down to 1 (using budget-lean evaluation)
        for d in range(requested_days - 1, 0, -1):
            trial_end = (start_dt + timedelta(days=d - 1)).strftime("%Y-%m-%d")
            trial_plan = generate_itinerary_plan(
                origin=origin, destination=destination,
                start_date=start_date, end_date=trial_end,
                traveler_count=traveler_count, budget=budget,
                trip_type="DAY_TRIP" if d == 1 and trip_type != "INTERNATIONAL" else trip_type,
                primary_goal="budget check",
                db=db, origin_lat=origin_lat, origin_lon=origin_lon,
                use_live_maps=False
            )
            if trial_plan["total_estimated_cost"] <= budget:
                suggested_days = d
                suggested_days_cost = float(trial_plan["total_estimated_cost"])
                suggested_end_date = trial_end
                break

    raised_budget = _round_up_budget(est_cost)

    if is_feasible:
        message = (
            f"Your budget of ₹{int(budget):,} comfortably covers a {requested_days}-day "
            f"{destination} trip for {traveler_count} traveler(s) (est. ₹{int(est_cost):,})."
        )
    elif suggested_days is not None:
        message = (
            f"Your budget of ₹{int(budget):,} is ₹{int(shortfall):,} short for a {requested_days}-day "
            f"{destination} trip for {traveler_count} traveler(s) (minimum est. ₹{int(est_cost):,}). "
            f"We suggest reducing the trip to {suggested_days} day{'s' if suggested_days > 1 else ''} "
            f"(est. ₹{int(suggested_days_cost):,}), or raising your budget to ₹{int(raised_budget):,} to keep all {requested_days} days."
        )
    else:
        message = (
            f"Your budget of ₹{int(budget):,} is ₹{int(shortfall):,} short even for a 1-day "
            f"{destination} trip for {traveler_count} traveler(s) (est. ₹{int(est_cost):,} for {requested_days} day{'s' if requested_days > 1 else ''}). "
            f"Please raise your budget to ₹{int(raised_budget):,} for {destination} ({requested_days}d, {traveler_count} pax)."
        )

    return {
        "is_feasible": is_feasible,
        "destination": destination,
        "origin": origin,
        "traveler_count": traveler_count,
        "requested_days": requested_days,
        "user_budget": budget,
        "estimated_cost": est_cost,
        "budget_shortfall": shortfall,
        "suggested_days": suggested_days,
        "suggested_days_cost": suggested_days_cost,
        "suggested_end_date": suggested_end_date,
        "raised_budget": raised_budget,
        "budget_tier": plan["budget_tier"],
        "distance_km": plan["distance_km"],
        "duration_minutes": plan["duration_minutes"],
        "route_provider": plan["route_provider"],
        "message": message,
    }
