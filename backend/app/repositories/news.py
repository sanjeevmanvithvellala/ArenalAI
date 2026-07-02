from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.news import News
from app.repositories.base import BaseRepository

class NewsRepository(BaseRepository[News]):
    def __init__(self):
        super().__init__(News)

    async def get_latest_news(
        self,
        db: AsyncSession,
        *,
        category: Optional[str] = None,
        is_important: Optional[bool] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[News]:
        query = select(News)
        
        if category:
            query = query.filter(News.category.ilike(category))
        if is_important is not None:
            query = query.filter(News.is_important == is_important)
            
        result = await db.execute(
            query.order_by(News.published_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_group_id(self, db: AsyncSession, group_id: str) -> List[News]:
        result = await db.execute(
            select(News).filter(News.duplicate_group_id == group_id).order_by(News.published_at.desc())
        )
        return list(result.scalars().all())

news_repository = NewsRepository()
