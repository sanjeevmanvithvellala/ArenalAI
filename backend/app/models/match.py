import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class Match(Base):
    __tablename__ = "match"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    home_team_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("team.id", ondelete="CASCADE"), nullable=False)
    away_team_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("team.id", ondelete="CASCADE"), nullable=False)
    sport: Mapped[str] = mapped_column(String(100), nullable=False)
    match_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="upcoming", nullable=False)  # "upcoming", "live", "completed"
    score: Mapped[str] = mapped_column(String(100), default="0 - 0", nullable=False)  # e.g., "3 - 2" or "180/4 - 178/8"
    
    # Advanced visualization data
    momentum_data: Mapped[list] = mapped_column(JSON, default=list, nullable=False)  # list of timeline ratings for graphs
    win_probability: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)  # Home team win probability (0.0 to 1.0)
    
    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")
    prediction = relationship("Prediction", back_populates="match", uselist=False, cascade="all, delete-orphan")
