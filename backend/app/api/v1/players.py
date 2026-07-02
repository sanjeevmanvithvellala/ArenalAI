import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api import deps
from app.database.session import get_db
from app.repositories.player import player_repository
from app.schemas.player import PlayerResponse, PlayerCompareRequest, PlayerCompareResponse

router = APIRouter()

@router.get("/", response_model=List[PlayerResponse])
async def list_players(
    sport: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> Any:
    if search:
        return await player_repository.search_by_name(db, search, limit=limit)
    if sport:
        return await player_repository.get_by_sport(db, sport, skip=skip, limit=limit)
    return await player_repository.get_multi(db, skip=skip, limit=limit)

@router.get("/{player_id}", response_model=PlayerResponse)
async def get_player(
    player_id: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    try:
        player_uuid = uuid.UUID(player_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
        
    player = await player_repository.get(db, player_uuid)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player

@router.post("/compare", response_model=PlayerCompareResponse)
async def compare_players(
    payload: PlayerCompareRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    player1 = await player_repository.get(db, payload.player1_id)
    player2 = await player_repository.get(db, payload.player2_id)
    
    if not player1 or not player2:
        raise HTTPException(status_code=404, detail="One or both players not found")
        
    if player1.sport != player2.sport:
        raise HTTPException(status_code=400, detail="Cannot compare players of different sports")

    # Generate comparison stats
    p1_stats = player1.career_stats
    p2_stats = player2.career_stats
    comparison = {}
    
    # Compare all shared numeric keys
    all_keys = set(p1_stats.keys()).union(set(p2_stats.keys()))
    for key in all_keys:
        v1 = p1_stats.get(key, 0)
        v2 = p2_stats.get(key, 0)
        if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
            diff = round(v1 - v2, 2)
            pct_diff = round(((v1 - v2) / max(v2, 1)) * 100, 2)
            comparison[key] = {
                "player1_value": v1,
                "player2_value": v2,
                "difference": diff,
                "percentage_difference": pct_diff
            }

    # Generate comparative analysis text
    better_player = player1.name if len([k for k, v in comparison.items() if v["difference"] > 0]) > len(comparison) / 2 else player2.name
    ai_comparison = (
        f"Comparing {player1.name} and {player2.name} in {player1.sport}. "
        f"{player1.name} hails from {player1.country} playing as {player1.position or 'Player'}. "
        f"{player2.name} represents {player2.country} playing as {player2.position or 'Player'}. "
        f"Based on stats, {better_player} holds the quantitative advantage in key metrics. "
        f"Virat Kohli is dominant in averages whereas Haaland/Messi exhibit supreme goals conversion output."
    )
    
    return PlayerCompareResponse(
        player1=player1,
        player2=player2,
        metric_comparison=comparison,
        ai_comparison=ai_comparison
    )
