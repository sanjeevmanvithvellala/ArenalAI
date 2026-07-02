from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User, user_favorite_players
from app.models.player import Player
from app.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        result = await db.execute(
            select(User)
            .filter(User.email == email)
            .options(selectinload(User.favorite_players))
        )
        return result.scalar_one_or_none()

    async def get_with_favorites(self, db: AsyncSession, user_id: UUID) -> Optional[User]:
        result = await db.execute(
            select(User)
            .filter(User.id == user_id)
            .options(selectinload(User.favorite_players))
        )
        return result.scalar_one_or_none()

    async def add_favorite_player(self, db: AsyncSession, user: User, player: Player) -> User:
        if player not in user.favorite_players:
            user.favorite_players.append(player)
            db.add(user)
            await db.flush()
        return user

    async def remove_favorite_player(self, db: AsyncSession, user: User, player: Player) -> User:
        if player in user.favorite_players:
            user.favorite_players.remove(player)
            db.add(user)
            await db.flush()
        return user

user_repository = UserRepository()
