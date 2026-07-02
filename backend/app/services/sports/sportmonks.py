from typing import Dict, Any, List
import httpx
from app.core.config import settings
from app.services.sports.base import BaseSportsAdapter

class SportMonksAdapter(BaseSportsAdapter):
    def __init__(self):
        self.api_key = settings.SPORTMONKS_API_KEY
        self.base_url = "https://api.sportmonks.com/v3"

    async def get_live_score(self, match_id: str) -> Dict[str, Any]:
        if "mock" in self.api_key:
            return {
                "match_id": match_id,
                "score": "MCI 2 - 1 ARS",
                "status": "live",
                "win_probability": 0.68,
                "provider": "sportmonks"
            }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.base_url}/football/fixtures/{match_id}?api_token={self.api_key}", timeout=10.0)
                if response.status_code == 200:
                    return {"match_id": match_id, "data": response.json(), "provider": "sportmonks"}
            except Exception:
                pass
            return {"match_id": match_id, "score": "Unavailable", "status": "unknown", "provider": "sportmonks"}

    async def get_player_stats(self, player_name: str, sport: str) -> Dict[str, Any]:
        return {
            "name": player_name,
            "sport": sport,
            "provider": "sportmonks",
            "stats": {"rating": 8.5}
        }

    async def get_team_stats(self, team_name: str, sport: str) -> Dict[str, Any]:
        return {
            "name": team_name,
            "sport": sport,
            "provider": "sportmonks",
            "statistics": {"win_pct": 74.5}
        }

    async def get_upcoming_matches(self, sport: str) -> List[Dict[str, Any]]:
        return [
            {
                "home_team": "Arsenal",
                "away_team": "Manchester City",
                "sport": "football",
                "status": "upcoming",
                "provider": "sportmonks"
            }
        ]
