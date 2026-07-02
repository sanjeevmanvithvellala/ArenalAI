import asyncio
import pytest
import pytest_asyncio
from typing import AsyncGenerator
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from main import app
from app.database.session import get_db
from app.models.base import Base

# Setup in-memory SQLite for testing async SQLAlchemy
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

from app.core.config import settings

# Force mock mode for all APIs during testing
settings.CRICBUZZ_API_KEY = "mock_cricbuzz_key"
settings.ESPN_API_KEY = "mock_espn_key"
settings.API_FOOTBALL_KEY = "mock_football_key"
settings.SPORTMONKS_API_KEY = "mock_sportmonks_key"
settings.OPENAI_API_KEY = "mock_openai_key"

@pytest.fixture(scope="session", autouse=True)
def override_db_session():
    import app.database.session
    import app.database.seed
    import app.agents.stats
    
    # Save original values
    original_maker = app.database.session.async_session_maker
    original_engine = app.database.session.engine
    
    # Override with test values
    app.database.session.async_session_maker = TestingSessionLocal
    app.database.session.engine = engine
    
    app.database.seed.async_session_maker = TestingSessionLocal
    app.database.seed.engine = engine
    
    app.agents.stats.async_session_maker = TestingSessionLocal
    
    yield
    
    # Restore original values
    app.database.session.async_session_maker = original_maker
    app.database.session.engine = original_engine
    
    app.database.seed.async_session_maker = original_maker
    app.database.seed.engine = original_engine
    
    app.agents.stats.async_session_maker = original_maker


@pytest_asyncio.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest_asyncio.fixture(scope="function")
async def db() -> AsyncGenerator[AsyncSession, None]:
    # Create the database schema tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
            
    # Tear down database schema
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture(scope="function")
async def client(db: AsyncSession) -> AsyncGenerator[TestClient, None]:
    # Override get_db dependency
    async def _get_test_db():
        yield db
        
    app.dependency_overrides[get_db] = _get_test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
