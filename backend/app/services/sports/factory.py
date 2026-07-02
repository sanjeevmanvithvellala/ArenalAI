from app.services.sports.base import BaseSportsAdapter
from app.services.sports.cricbuzz import CricbuzzAdapter
from app.services.sports.espn import ESPNAdapter
from app.services.sports.football import APIFootballAdapter
from app.services.sports.sportmonks import SportMonksAdapter

class SportsAdapterFactory:
    @staticmethod
    def get_adapter(provider: str) -> BaseSportsAdapter:
        provider_lower = provider.lower().strip()
        if provider_lower == "cricbuzz":
            return CricbuzzAdapter()
        elif provider_lower == "espn":
            return ESPNAdapter()
        elif provider_lower == "api-football":
            return APIFootballAdapter()
        elif provider_lower == "sportmonks":
            return SportMonksAdapter()
        else:
            # Fallback to ESPN as a generic adapter
            return ESPNAdapter()

    @staticmethod
    def get_default_adapter_for_sport(sport: str) -> BaseSportsAdapter:
        sport_lower = sport.lower().strip()
        if sport_lower == "cricket":
            return CricbuzzAdapter()
        else:
            return APIFootballAdapter()
