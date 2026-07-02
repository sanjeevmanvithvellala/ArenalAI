import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.repositories.team import team_repository
from app.schemas.team import TeamResponse

router = APIRouter()

@router.get("/", response_model=List[TeamResponse])
async def list_teams(
    sport: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> Any:
    if search:
        return await team_repository.get_by_name(db, search)
    if sport:
        return await team_repository.get_by_sport(db, sport, skip=skip, limit=limit)
    return await team_repository.get_multi(db, skip=skip, limit=limit)

@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    try:
        team_uuid = uuid.UUID(team_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
        
    team = await team_repository.get(db, team_uuid)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team
