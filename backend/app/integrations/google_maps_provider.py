import math
from typing import Dict, Any, Optional, Tuple
import httpx

from app.config import settings
from app.integrations.base import MapsProvider


def _haversine_km(c1: Tuple[float, float], c2: Tuple[float, float]) -> float:
    r = 6371.0
    lat1, lon1 = c1
    lat2, lon2 = c2
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _estimate_from_coords(origin_c: Tuple[float, float], dest_c: Tuple[float, float], mode: str) -> Dict[str, Any]:
    straight_km = _haversine_km(origin_c, dest_c)
    # Realistic road multiplier for India (~1.24x straight-line distance)
    road_km = round(straight_km * (1.0 if mode == "flight" else 1.24), 1)
    speed_kmh = 650.0 if mode == "flight" else 52.0 if road_km <= 220 else 60.0
    duration_min = max(15, int(round((road_km / speed_kmh) * 60)))
    return {
        "distance_km": road_km,
        "duration_minutes": duration_min,
        "straight_line_km": round(straight_km, 1),
    }


def _extract_city_from_address_components(components: list) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    city = state = country = None
    for comp in components:
        types = comp.get("types", [])
        if "locality" in types and not city:
            city = comp.get("long_name")
        elif "administrative_area_level_2" in types and not city:
            city = comp.get("long_name")
        elif "administrative_area_level_1" in types and not state:
            state = comp.get("long_name")
        elif "country" in types and not country:
            country = comp.get("long_name")
    return city, state, country


class GoogleMapsProvider(MapsProvider):
    """Real Google Maps Platform integration (Geocoding + Distance Matrix)."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def geocode_place(self, place_name: str) -> Optional[Dict[str, Any]]:
        try:
            res = httpx.get(
                "https://maps.googleapis.com/maps/api/geocode/json",
                params={"address": place_name, "key": self.api_key},
                timeout=6.0,
            )
            data = res.json()
            if data.get("status") == "OK" and data.get("results"):
                top = data["results"][0]
                loc = top["geometry"]["location"]
                city, state, country = _extract_city_from_address_components(top.get("address_components", []))
                return {
                    "name": city or place_name,
                    "state": state,
                    "country": country,
                    "formatted_address": top.get("formatted_address", place_name),
                    "latitude": float(loc["lat"]),
                    "longitude": float(loc["lng"]),
                    "provider": "google_maps",
                }
        except Exception:
            pass
        return None

    def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        try:
            res = httpx.get(
                "https://maps.googleapis.com/maps/api/geocode/json",
                params={"latlng": f"{lat},{lon}", "key": self.api_key},
                timeout=6.0,
            )
            data = res.json()
            if data.get("status") == "OK" and data.get("results"):
                top = data["results"][0]
                city, state, country = _extract_city_from_address_components(top.get("address_components", []))
                return {
                    "name": city or "Current Location",
                    "state": state,
                    "country": country,
                    "formatted_address": top.get("formatted_address", f"{lat:.4f}, {lon:.4f}"),
                    "latitude": lat,
                    "longitude": lon,
                    "provider": "google_maps",
                }
        except Exception:
            pass
        return None

    def get_travel_time(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        g_mode = mode if mode in ("driving", "walking", "bicycling", "transit") else "driving"
        try:
            res = httpx.get(
                "https://maps.googleapis.com/maps/api/distancematrix/json",
                params={
                    "origins": origin,
                    "destinations": destination,
                    "mode": g_mode,
                    "key": self.api_key,
                },
                timeout=6.0,
            )
            data = res.json()
            if data.get("status") == "OK":
                el = data["rows"][0]["elements"][0]
                if el.get("status") == "OK":
                    return {
                        "origin": origin,
                        "destination": destination,
                        "mode": g_mode,
                        "distance_km": round(el["distance"]["value"] / 1000.0, 1),
                        "duration_minutes": max(1, int(round(el["duration"]["value"] / 60.0))),
                        "duration_text": el["duration"]["text"],
                        "distance_text": el["distance"]["text"],
                        "traffic_condition": "LIVE",
                        "provider": "google_maps",
                    }
        except Exception:
            pass
        return SmartFallbackMapsProvider().get_travel_time(origin, destination, mode)


class SmartFallbackMapsProvider(MapsProvider):
    """
    Zero-key fallback using OpenStreetMap Nominatim (geocoding/reverse-geocoding)
    + OSRM road routing, with fast local coordinate fallback if offline.
    """

    HEADERS = {"User-Agent": "AgenticTravelIntelligence/1.0"}

    def geocode_place(self, place_name: str) -> Optional[Dict[str, Any]]:
        try:
            res = httpx.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": place_name, "format": "json", "limit": 1, "addressdetails": 1},
                headers=self.HEADERS,
                timeout=4.0,
            )
            items = res.json()
            if items:
                top = items[0]
                addr = top.get("address", {})
                city = (
                    addr.get("city")
                    or addr.get("town")
                    or addr.get("village")
                    or addr.get("county")
                    or addr.get("state_district")
                    or place_name
                )
                return {
                    "name": city,
                    "state": addr.get("state"),
                    "country": addr.get("country"),
                    "formatted_address": top.get("display_name", place_name),
                    "latitude": float(top["lat"]),
                    "longitude": float(top["lon"]),
                    "provider": "osm_nominatim",
                }
        except Exception:
            pass
        return None

    def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        try:
            res = httpx.get(
                "https://nominatim.openstreetmap.org/reverse",
                params={"lat": lat, "lon": lon, "format": "json", "addressdetails": 1},
                headers=self.HEADERS,
                timeout=4.0,
            )
            data = res.json()
            addr = data.get("address", {})
            city = (
                addr.get("city")
                or addr.get("town")
                or addr.get("suburb")
                or addr.get("village")
                or addr.get("county")
                or addr.get("state_district")
                or "Current Location"
            )
            return {
                "name": city,
                "state": addr.get("state"),
                "country": addr.get("country"),
                "formatted_address": data.get("display_name", f"{lat:.4f}, {lon:.4f}"),
                "latitude": lat,
                "longitude": lon,
                "provider": "osm_nominatim",
            }
        except Exception:
            pass
        return None

    def get_route_by_coords(
        self,
        origin_coords: Tuple[float, float],
        dest_coords: Tuple[float, float],
        mode: str = "driving",
    ) -> Dict[str, Any]:
        if mode != "flight":
            try:
                lat1, lon1 = origin_coords
                lat2, lon2 = dest_coords
                url = f"https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}"
                res = httpx.get(url, params={"overview": "false"}, timeout=3.5)
                data = res.json()
                if data.get("code") == "Ok" and data.get("routes"):
                    r = data["routes"][0]
                    return {
                        "distance_km": round(r["distance"] / 1000.0, 1),
                        "duration_minutes": max(10, int(round(r["duration"] / 60.0))),
                        "provider": "osrm_road",
                    }
            except Exception:
                pass
        est = _estimate_from_coords(origin_coords, dest_coords, mode)
        est["provider"] = "estimated_road"
        return est

    def get_travel_time(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        from app.agents.destination_agent import get_city_coords

        o_c = get_city_coords(origin)
        d_c = get_city_coords(destination)
        res = self.get_route_by_coords(o_c, d_c, mode)
        return {
            "origin": origin,
            "destination": destination,
            "mode": mode,
            "distance_km": res["distance_km"],
            "duration_minutes": res["duration_minutes"],
            "traffic_condition": "NORMAL",
            "provider": res["provider"],
        }


def build_google_maps_directions_url(origin: str, destination: str, mode: str = "driving") -> str:
    from urllib.parse import quote_plus
    return f"https://www.google.com/maps/dir/?api=1&origin={quote_plus(origin)}&destination={quote_plus(destination)}&travelmode={mode}"


def get_active_maps_provider():
    if settings.GOOGLE_MAPS_API_KEY:
        return GoogleMapsProvider(settings.GOOGLE_MAPS_API_KEY)
    return SmartFallbackMapsProvider()
