from typing import List
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.player import Player
from app.repositories.base import BaseRepository

class PlayerRepository(BaseRepository[Player]):
    def __init__(self):
        super().__init__(Player)

    async def get_by_sport(self, db: AsyncSession, sport: str, skip: int = 0, limit: int = 100) -> List[Player]:
        result = await db.execute(
            select(Player)
            .filter(Player.sport.ilike(sport))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def search_by_name(self, db: AsyncSession, query: str, limit: int = 10) -> List[Player]:
        result = await db.execute(
            select(Player)
            .filter(Player.name.ilike(f"%{query}%"))
            .limit(limit)
        )
        return list(result.scalars().all())

player_repository = PlayerRepository()
