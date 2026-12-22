from app.config import settings
from app.integrations.base import TravelProvider, WeatherProvider, MapsProvider
from app.integrations.mock_providers import MockTravelProvider, MockWeatherProvider
from app.integrations.google_maps_provider import GoogleMapsProvider, SmartFallbackMapsProvider

def get_travel_provider() -> TravelProvider:
    return MockTravelProvider()

def get_weather_provider() -> WeatherProvider:
    return MockWeatherProvider()

def get_maps_provider() -> MapsProvider:
    if settings.GOOGLE_MAPS_API_KEY:
        return GoogleMapsProvider(settings.GOOGLE_MAPS_API_KEY)
    return SmartFallbackMapsProvider()
