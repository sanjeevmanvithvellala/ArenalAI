import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.schemas.team import TeamResponse
from app.schemas.prediction import PredictionResponse

class MatchBase(BaseModel):
    sport: str
    match_time: datetime
    status: str  # "upcoming", "live", "completed"
    score: str
    momentum_data: List[Dict[str, Any]] = []
    win_probability: float = 0.5

class MatchCreate(BaseModel):
    home_team_id: uuid.UUID
    away_team_id: uuid.UUID
    sport: str
    match_time: datetime
    status: str = "upcoming"
    score: str = "0 - 0"
    momentum_data: List[Dict[str, Any]] = []
    win_probability: float = 0.5

class MatchResponse(MatchBase):
    id: uuid.UUID
    home_team: TeamResponse
    away_team: TeamResponse
    prediction: Optional[PredictionResponse] = None

    class Config:
        from_attributes = True

class MatchLiveUpdate(BaseModel):
    score: str
    status: str
    momentum_data: Optional[List[Dict[str, Any]]] = None
    win_probability: Optional[float] = None
