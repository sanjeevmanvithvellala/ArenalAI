import uuid
from typing import Dict, Any, Optional
from pydantic import BaseModel

class TeamBase(BaseModel):
    name: str
    sport: str
    country: str
    logo_url: Optional[str] = None
    statistics: Dict[str, Any] = {}

class TeamCreate(TeamBase):
    pass

class TeamResponse(TeamBase):
    id: uuid.UUID
    ai_insights: Optional[str] = None

    class Config:
        from_attributes = True
