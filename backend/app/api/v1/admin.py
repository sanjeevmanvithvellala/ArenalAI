from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api import deps
from app.database.session import get_db
from app.models.user import User
from app.models.saved_search import SavedSearch
from app.database.seed import seed_db
from app.schemas.auth import UserResponse

router = APIRouter()

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    """List all registered users (Admin only)."""
    result = await db.execute(select(User))
    return list(result.scalars().all())

@router.get("/searches")
async def list_saved_searches(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    """Check recent saved search queries (Admin only)."""
    result = await db.execute(select(SavedSearch).order_by(SavedSearch.created_at.desc()).limit(100))
    searches = result.scalars().all()
    return [{"id": s.id, "user_id": s.user_id, "query": s.query, "created_at": s.created_at} for s in searches]

@router.post("/reseed")
async def trigger_reseed(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    """Manually clear and reseed the databases (Admin only)."""
    try:
        await seed_db()
        return {"status": "success", "message": "Database reseeded successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Reseed failed: {str(e)}"
        )
