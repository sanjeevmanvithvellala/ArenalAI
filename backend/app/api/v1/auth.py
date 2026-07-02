from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.api import deps
from app.database.session import get_db
from app.models.user import User
from app.repositories.user import user_repository
from app.repositories.player import player_repository
from app.schemas.auth import UserCreate, UserResponse, Token
from app.schemas.player import PlayerResponse
from app.services.auth import auth_service

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)) -> Any:
    user = await auth_service.register(db, user_in)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists."
        )
    return user

@router.post("/login", response_model=Token)
async def login(
    db: AsyncSession = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    user = await auth_service.authenticate(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password."
        )
    return auth_service.create_tokens_for_user(user)

@router.get("/me", response_model=UserResponse)
async def read_user_me(current_user: User = Depends(deps.get_current_user)) -> Any:
    return current_user

@router.get("/me/favorites", response_model=List[PlayerResponse])
async def get_favorite_players(
    current_user: User = Depends(deps.get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    user = await user_repository.get_with_favorites(db, current_user.id)
    return user.favorite_players if user else []

@router.post("/me/favorites/{player_id}", response_model=UserResponse)
async def add_favorite_player(
    player_id: str,
    current_user: User = Depends(deps.get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    import uuid
    player_uuid = uuid.UUID(player_id)
    player = await player_repository.get(db, player_uuid)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    user = await user_repository.get_with_favorites(db, current_user.id)
    return await user_repository.add_favorite_player(db, user, player)

@router.delete("/me/favorites/{player_id}", response_model=UserResponse)
async def remove_favorite_player(
    player_id: str,
    current_user: User = Depends(deps.get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    import uuid
    player_uuid = uuid.UUID(player_id)
    player = await player_repository.get(db, player_uuid)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    user = await user_repository.get_with_favorites(db, current_user.id)
    return await user_repository.remove_favorite_player(db, user, player)
