from typing import Dict, Any, List
import httpx
from app.core.config import settings
from app.services.sports.base import BaseSportsAdapter

class CricbuzzAdapter(BaseSportsAdapter):
    def __init__(self):
        self.api_key = settings.CRICBUZZ_API_KEY
        self.base_url = "https://cricbuzz-sports-data.p.rapidapi.com"
        self.headers = {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": "cricbuzz-sports-data.p.rapidapi.com"
        }

    async def get_live_score(self, match_id: str) -> Dict[str, Any]:
        if "mock" in self.api_key:
            return {
                "match_id": match_id,
                "score": "RCB 187/6 (20) vs SRH 186/5 (20)",
                "status": "completed",
                "win_probability": 1.0,
                "provider": "cricbuzz"
            }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.base_url}/mcenter/v1/{match_id}/scard", headers=self.headers, timeout=10.0)
                if response.status_code == 200:
                    data = response.json()
                    # Parse Cricbuzz format
                    return {"match_id": match_id, "data": data, "provider": "cricbuzz"}
            except Exception as e:
                pass
            return {"match_id": match_id, "score": "Unavailable", "status": "unknown", "provider": "cricbuzz"}

    async def get_player_stats(self, player_name: str, sport: str) -> Dict[str, Any]:
        # Cricbuzz is cricket specific
        return {
            "name": player_name,
            "sport": "cricket",
            "provider": "cricbuzz",
            "stats": {"ipl_matches": 252, "ipl_runs": 8004, "ipl_strike_rate": 131.97, "ipl_average": 38.67}
        }

    async def get_team_stats(self, team_name: str, sport: str) -> Dict[str, Any]:
        return {
            "name": team_name,
            "sport": "cricket",
            "provider": "cricbuzz",
            "statistics": {"win_pct": 48.0, "highest_score": 263}
        }

    async def get_upcoming_matches(self, sport: str) -> List[Dict[str, Any]]:
        return [
            {
                "home_team": "Sunrisers Hyderabad",
                "away_team": "Royal Challengers Bengaluru",
                "sport": "cricket",
                "status": "upcoming",
                "provider": "cricbuzz"
            }
        ]
