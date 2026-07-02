import uuid
from sqlalchemy import String, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class Team(Base):
    __tablename__ = "team"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    sport: Mapped[str] = mapped_column(String(100), nullable=False)  # "cricket" or "football"
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    logo_url: Mapped[str] = mapped_column(String(500), nullable=True)

    # Core statistics (aggregated stats like win_pct, home_vs_away, batting, bowling, possession, passing, expected_goals)
    statistics: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    
    # AI summary insights
    ai_insights: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    home_matches = relationship("Match", foreign_keys="[Match.home_team_id]", back_populates="home_team")
    away_matches = relationship("Match", foreign_keys="[Match.away_team_id]", back_populates="away_team")
