import uuid
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.repositories.match import match_repository
from app.schemas.match import MatchResponse

router = APIRouter()

@router.get("/", response_model=List[MatchResponse])
async def list_matches(
    sport: Optional[str] = None,
    status: Optional[str] = None,
    team_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> Any:
    team_uuid = None
    if team_id:
        try:
            team_uuid = uuid.UUID(team_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid team_id UUID format")
            
    return await match_repository.get_matches(
        db, sport=sport, status=status, team_id=team_uuid, skip=skip, limit=limit
    )

@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    try:
        match_uuid = uuid.UUID(match_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
        
    match = await match_repository.get_match_with_details(db, match_uuid)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match
