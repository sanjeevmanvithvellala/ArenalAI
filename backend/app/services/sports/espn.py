from typing import Dict, Any, List
import httpx
from app.core.config import settings
from app.services.sports.base import BaseSportsAdapter

class ESPNAdapter(BaseSportsAdapter):
    def __init__(self):
        self.api_key = settings.ESPN_API_KEY
        self.base_url = "https://site.api.espn.com/apis/site/v2/sports"

    async def get_live_score(self, match_id: str) -> Dict[str, Any]:
        if "mock" in self.api_key:
            return {
                "match_id": match_id,
                "score": "MCI 2 - 1 ARS",
                "status": "live",
                "win_probability": 0.68,
                "provider": "espn"
            }
        
        async with httpx.AsyncClient() as client:
            try:
                # ESPN API has public endpoints for scores
                response = await client.get(f"{self.base_url}/soccer/eng.1/summary?event={match_id}", timeout=10.0)
                if response.status_code == 200:
                    return {"match_id": match_id, "data": response.json(), "provider": "espn"}
            except Exception:
                pass
            return {"match_id": match_id, "score": "Unavailable", "status": "unknown", "provider": "espn"}

    async def get_player_stats(self, player_name: str, sport: str) -> Dict[str, Any]:
        return {
            "name": player_name,
            "sport": sport,
            "provider": "espn",
            "stats": {"career_appearances": 140, "career_goals": 62}
        }

    async def get_team_stats(self, team_name: str, sport: str) -> Dict[str, Any]:
        return {
            "name": team_name,
            "sport": sport,
            "provider": "espn",
            "statistics": {"win_pct": 60.5}
        }

    async def get_upcoming_matches(self, sport: str) -> List[Dict[str, Any]]:
        return [
            {
                "home_team": "Arsenal",
                "away_team": "Manchester City",
                "sport": "football",
                "status": "upcoming",
                "provider": "espn"
            }
        ]
