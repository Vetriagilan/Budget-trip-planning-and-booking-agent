from abc import ABC, abstractmethod
from typing import Dict, List, Any

class TravelProvider(ABC):
    @abstractmethod
    def search_flights(self, origin: str, destination: str, date: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def search_hotels(self, destination: str, checkin: str, checkout: str) -> List[Dict[str, Any]]:
        pass

class WeatherProvider(ABC):
    @abstractmethod
    def get_forecast(self, destination: str, date: str) -> Dict[str, Any]:
        pass

class MapsProvider(ABC):
    @abstractmethod
    def get_travel_time(self, origin: str, destination: str, mode: str = "driving") -> Dict[str, Any]:
        pass
