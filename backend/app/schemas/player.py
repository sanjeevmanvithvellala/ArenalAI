import uuid
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class PlayerBase(BaseModel):
    name: str
    sport: str
    country: str
    position: Optional[str] = None
    career_stats: Dict[str, Any] = {}
    recent_form: List[Any] = []
    strengths: List[str] = []
    weaknesses: List[str] = []

class PlayerCreate(PlayerBase):
    pass

class PlayerResponse(PlayerBase):
    id: uuid.UUID
    ai_summary: Optional[str] = None

    class Config:
        from_attributes = True

class PlayerCompareRequest(BaseModel):
    player1_id: uuid.UUID
    player2_id: uuid.UUID

class PlayerCompareResponse(BaseModel):
    player1: PlayerResponse
    player2: PlayerResponse
    metric_comparison: Dict[str, Dict[str, Any]]
    ai_comparison: str
