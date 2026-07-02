from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.match import Match
from app.repositories.base import BaseRepository

class MatchRepository(BaseRepository[Match]):
    def __init__(self):
        super().__init__(Match)

    async def get_matches(
        self,
        db: AsyncSession,
        *,
        sport: Optional[str] = None,
        status: Optional[str] = None,
        team_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Match]:
        query = select(Match).options(
            selectinload(Match.home_team),
            selectinload(Match.away_team),
            selectinload(Match.prediction)
        )
        
        if sport:
            query = query.filter(Match.sport.ilike(sport))
        if status:
            query = query.filter(Match.status == status)
        if team_id:
            query = query.filter(
                or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
            )
            
        result = await db.execute(query.order_by(Match.match_time.desc()).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def get_match_with_details(self, db: AsyncSession, match_id: UUID) -> Optional[Match]:
        result = await db.execute(
            select(Match)
            .filter(Match.id == match_id)
            .options(
                selectinload(Match.home_team),
                selectinload(Match.away_team),
                selectinload(Match.prediction)
            )
        )
        return result.scalar_one_or_none()

match_repository = MatchRepository()
