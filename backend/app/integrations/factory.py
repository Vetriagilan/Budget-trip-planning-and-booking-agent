from app.config import settings
from app.integrations.base import TravelProvider, WeatherProvider, MapsProvider
from app.integrations.mock_providers import MockTravelProvider, MockWeatherProvider, MockMapsProvider

def get_travel_provider() -> TravelProvider:
    # If Amadeus keys are set, return Amadeus provider (or fallback to Mock)
    return MockTravelProvider()

def get_weather_provider() -> WeatherProvider:
    # If OpenWeather key is set, return OpenWeather provider (or fallback to Mock)
    return MockWeatherProvider()

def get_maps_provider() -> MapsProvider:
    # If Google Maps key is set, return Google Maps provider (or fallback to Mock)
    return MockMapsProvider()
