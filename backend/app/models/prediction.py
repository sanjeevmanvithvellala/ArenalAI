import uuid
from sqlalchemy import String, Float, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class Prediction(Base):
    __tablename__ = "prediction"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("match.id", ondelete="CASCADE"), nullable=False)
    
    winner_predicted: Mapped[str] = mapped_column(String(255), nullable=True)
    player_of_match: Mapped[str] = mapped_column(String(255), nullable=True)
    highest_scorer: Mapped[str] = mapped_column(String(255), nullable=True)
    
    # Expected goals (football specific, empty for cricket)
    expected_goals_home: Mapped[float] = mapped_column(Float, nullable=True)
    expected_goals_away: Mapped[float] = mapped_column(Float, nullable=True)
    
    confidence_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    match = relationship("Match", back_populates="prediction")
