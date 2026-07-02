import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class News(Base):
    __tablename__ = "news"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=True)
    
    # Clustering field to group duplicate stories
    duplicate_group_id: Mapped[str] = mapped_column(String(255), index=True, nullable=True)
    
    published_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="General", nullable=False)  # "Cricket", "Football", etc.
    is_important: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
