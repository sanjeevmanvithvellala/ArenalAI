import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

class NewsBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    source: str
    url: Optional[str] = None
    duplicate_group_id: Optional[str] = None
    published_at: datetime
    category: str
    is_important: bool = False

class NewsCreate(NewsBase):
    pass

class NewsResponse(NewsBase):
    id: uuid.UUID

    class Config:
        from_attributes = True

class NewsGroupResponse(BaseModel):
    group_id: str
    primary_news: NewsResponse
    duplicates: List[NewsResponse]
