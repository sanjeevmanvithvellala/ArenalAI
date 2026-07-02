from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.models.player import Player
from app.models.team import Team

router = APIRouter()

@router.get("/leaderboard")
async def get_leaderboard(
    sport: str = "football",
    metric: str = "goals",
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Fetch top players ranked by specific metric (e.g. goals for football, ipl_runs for cricket)."""
    # Simple analytics query loading player objects
    result = await db.execute(
        select(Player).filter(Player.sport == sport)
    )
    players = result.scalars().all()
    
    leaderboard = []
    for player in players:
        val = player.career_stats.get(metric, 0)
        leaderboard.append({
            "player_id": player.id,
            "name": player.name,
            "country": player.country,
            "position": player.position,
            "metric_value": val
        })
        
    leaderboard.sort(key=lambda x: x["metric_value"], reverse=True)
    return leaderboard[:10]

@router.get("/team-ranks")
async def get_team_ranks(
    sport: str = "football",
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Fetch teams ranked by win percentage."""
    result = await db.execute(
        select(Team).filter(Team.sport == sport)
    )
    teams = result.scalars().all()
    
    ranks = []
    for team in teams:
        win_pct = team.statistics.get("win_pct", 50.0)
        ranks.append({
            "team_id": team.id,
            "name": team.name,
            "win_percentage": win_pct,
            "stats": team.statistics
        })
        
    ranks.sort(key=lambda x: x["win_percentage"], reverse=True)
    return ranks
