from typing import Any, List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.schemas.news import NewsGroupResponse, NewsResponse
from app.services.news import news_service

router = APIRouter()

@router.get("/", response_model=List[NewsGroupResponse])
async def list_grouped_news(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Fetch recent news articles grouped together by story duplication."""
    return await news_service.get_latest_news_grouped(db, category=category, skip=skip, limit=limit)
