from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api import deps
from app.database.session import get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat import chat_service

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def process_chat(
    chat_in: ChatRequest,
    db: AsyncSession = Depends(get_db),
    # Optional authentication
    current_user: Any = Depends(deps.get_optional_user)
) -> Any:
    """Submit a question to the multi-agent sports system."""
    # Handle optional authentication securely
    user_id = current_user.id if current_user else None
    return await chat_service.process_chat_message(db, user_id, chat_in)
