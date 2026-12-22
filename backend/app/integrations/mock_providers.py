from typing import Dict, List, Any
from app.integrations.base import TravelProvider, WeatherProvider, MapsProvider

class MockTravelProvider(TravelProvider):
    def search_flights(self, origin: str, destination: str, date: str) -> List[Dict[str, Any]]:
        return [
            {
                "flight_number": "AI-502",
                "airline": "Air India",
                "origin": origin,
                "destination": destination,
                "departure_time": f"{date}T07:00:00",
                "arrival_time": f"{date}T09:45:00",
                "price": 4500.0,
                "status": "ON_TIME"
            },
            {
                "flight_number": "6E-214",
                "airline": "IndiGo",
                "origin": origin,
                "destination": destination,
                "departure_time": f"{date}T10:15:00",
                "arrival_time": f"{date}T13:00:00",
                "price": 3800.0,
                "status": "ON_TIME"
            }
        ]

    def search_hotels(self, destination: str, checkin: str, checkout: str) -> List[Dict[str, Any]]:
        return [
            {
                "name": f"Grand Horizon Resort {destination}",
                "rating": 4.6,
                "price_per_night": 3200.0,
                "amenities": ["Pool", "Breakfast Included", "WiFi", "Spa"],
                "address": f"Beach Road, {destination}"
            },
            {
                "name": f"Heritage Stay {destination}",
                "rating": 4.4,
                "price_per_night": 1800.0,
                "amenities": ["WiFi", "AC", "Garden"],
                "address": f"Old Town, {destination}"
            }
        ]

class MockWeatherProvider(WeatherProvider):
    def get_forecast(self, destination: str, date: str) -> Dict[str, Any]:
        return {
            "destination": destination,
            "date": date,
            "condition": "Sunny",
            "temperature_celsius": 28,
            "rain_probability_pct": 10,
            "wind_speed_kmh": 12,
            "is_adverse": False
        }

class MockMapsProvider(MapsProvider):
    def get_travel_time(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        return {
            "origin": origin,
            "destination": destination,
            "mode": mode,
            "distance_km": 160.0 if "Pondicherry" in destination else 650.0,
            "duration_minutes": 180 if "Pondicherry" in destination else 600,
            "traffic_condition": "NORMAL"
        }
