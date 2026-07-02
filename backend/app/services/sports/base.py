from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseSportsAdapter(ABC):
    @abstractmethod
    async def get_live_score(self, match_id: str) -> Dict[str, Any]:
        """Fetch live scores for a specific match."""
        pass

    @abstractmethod
    async def get_player_stats(self, player_name: str, sport: str) -> Dict[str, Any]:
        """Fetch player statistics from the third party API."""
        pass

    @abstractmethod
    async def get_team_stats(self, team_name: str, sport: str) -> Dict[str, Any]:
        """Fetch team profile details and statistics from the third party API."""
        pass

    @abstractmethod
    async def get_upcoming_matches(self, sport: str) -> List[Dict[str, Any]]:
        """Fetch a list of upcoming matches."""
        pass
