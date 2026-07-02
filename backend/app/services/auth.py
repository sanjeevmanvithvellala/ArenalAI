from datetime import timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from app.models.user import User
from app.repositories.user import user_repository
from app.schemas.auth import UserCreate, Token

class AuthService:
    async def authenticate(self, db: AsyncSession, email: str, password: str) -> Optional[User]:
        user = await user_repository.get_by_email(db, email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def register(self, db: AsyncSession, user_in: UserCreate) -> Optional[User]:
        existing_user = await user_repository.get_by_email(db, user_in.email)
        if existing_user:
            return None
        
        hashed_password = get_password_hash(user_in.password)
        obj_in = {
            "email": user_in.email,
            "hashed_password": hashed_password,
            "role": user_in.role
        }
        return await user_repository.create(db, obj_in=obj_in)

    def create_tokens_for_user(self, user: User) -> Token:
        access_token = create_access_token(subject=user.id)
        refresh_token = create_refresh_token(subject=user.id)
        return Token(access_token=access_token, refresh_token=refresh_token)

auth_service = AuthService()
