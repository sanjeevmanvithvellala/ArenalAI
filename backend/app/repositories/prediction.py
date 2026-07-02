from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.prediction import Prediction
from app.repositories.base import BaseRepository

class PredictionRepository(BaseRepository[Prediction]):
    def __init__(self):
        super().__init__(Prediction)

    async def get_by_match_id(self, db: AsyncSession, match_id: UUID) -> Optional[Prediction]:
        result = await db.execute(
            select(Prediction).filter(Prediction.match_id == match_id)
        )
        return result.scalar_one_or_none()

prediction_repository = PredictionRepository()
