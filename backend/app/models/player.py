import uuid
from sqlalchemy import String, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class Player(Base):
    __tablename__ = "player"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    sport: Mapped[str] = mapped_column(String(100), nullable=False)  # "cricket" or "football"
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[str] = mapped_column(String(100), nullable=True)  # e.g., "Batsman", "Forward"
    
    # Statistics and form (stored as schema-flexible JSON)
    # Cricket: matches, runs, wickets, avg, strike_rate, etc.
    # Football: matches, goals, assists, xG, pass_accuracy, etc.
    career_stats: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)  # List of recent match scores/ratings
    
    # Strengths and weaknesses
    strengths: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    
    # AI Summary
    ai_summary: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    favorited_by = relationship("User", secondary="user_favorite_players", back_populates="favorite_players")
