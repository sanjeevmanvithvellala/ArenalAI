import uuid
from typing import Optional
from pydantic import BaseModel

class PredictionBase(BaseModel):
    winner_predicted: Optional[str] = None
    player_of_match: Optional[str] = None
    highest_scorer: Optional[str] = None
    expected_goals_home: Optional[float] = None
    expected_goals_away: Optional[float] = None
    confidence_score: float = 0.5
    explanation: Optional[str] = None

class PredictionCreate(PredictionBase):
    match_id: uuid.UUID

class PredictionResponse(PredictionBase):
    id: uuid.UUID
    match_id: uuid.UUID

    class Config:
        from_attributes = True
