from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.team import Team
from app.repositories.base import BaseRepository

class TeamRepository(BaseRepository[Team]):
    def __init__(self):
        super().__init__(Team)

    async def get_by_sport(self, db: AsyncSession, sport: str, skip: int = 0, limit: int = 100) -> List[Team]:
        result = await db.execute(
            select(Team)
            .filter(Team.sport.ilike(sport))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_name(self, db: AsyncSession, name: str) -> List[Team]:
        result = await db.execute(
            select(Team)
            .filter(Team.name.ilike(f"%{name}%"))
        )
        return list(result.scalars().all())

team_repository = TeamRepository()
