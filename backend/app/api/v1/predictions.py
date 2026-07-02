import uuid
from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.repositories.match import match_repository
from app.repositories.prediction import prediction_repository
from app.schemas.prediction import PredictionResponse
from app.services.prediction import prediction_service

router = APIRouter()

@router.get("/{match_id}", response_model=PredictionResponse)
async def get_match_prediction(
    match_id: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    try:
        match_uuid = uuid.UUID(match_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid match ID format")
        
    prediction = await prediction_repository.get_by_match_id(db, match_uuid)
    if not prediction:
        # Auto generate on demand if not present
        match = await match_repository.get_match_with_details(db, match_uuid)
        if not match:
            raise HTTPException(status_code=404, detail="Match not found")
        prediction = await prediction_service.generate_prediction(db, match)
        
    return prediction

@router.post("/{match_id}/generate", response_model=PredictionResponse)
async def generate_match_prediction(
    match_id: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    try:
        match_uuid = uuid.UUID(match_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid match ID format")
        
    match = await match_repository.get_match_with_details(db, match_uuid)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
        
    return await prediction_service.generate_prediction(db, match)
