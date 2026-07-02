import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.middleware import MonitoringMiddleware, RateLimitMiddleware
from app.database.seed import seed_db

# Import routers
from app.api.v1.auth import router as auth_router
from app.api.v1.players import router as players_router
from app.api.v1.teams import router as teams_router
from app.api.v1.matches import router as matches_router
from app.api.v1.predictions import router as predictions_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.news import router as news_router
from app.api.v1.admin import router as admin_router
from app.api.v1.chat import router as chat_router
from app.api.v1.websocket import router as ws_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArenalAI.main")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="ArenalAI - Enterprise Sports Intelligence & AI Chat Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middlewares
app.add_middleware(RateLimitMiddleware, limit_per_minute=120)
app.add_middleware(MonitoringMiddleware)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught on request {request.method} {request.url.path}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again later."}
    )

# Include Routers
app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
app.include_router(players_router, prefix=f"{settings.API_V1_STR}/players", tags=["Players"])
app.include_router(teams_router, prefix=f"{settings.API_V1_STR}/teams", tags=["Teams"])
app.include_router(matches_router, prefix=f"{settings.API_V1_STR}/matches", tags=["Matches"])
app.include_router(predictions_router, prefix=f"{settings.API_V1_STR}/predictions", tags=["Predictions"])
app.include_router(analytics_router, prefix=f"{settings.API_V1_STR}/analytics", tags=["Analytics"])
app.include_router(news_router, prefix=f"{settings.API_V1_STR}/news", tags=["News Intelligence"])
app.include_router(admin_router, prefix=f"{settings.API_V1_STR}/admin", tags=["Admin Control"])
app.include_router(chat_router, prefix=f"{settings.API_V1_STR}/chat", tags=["AI Copilot Chat"])
app.include_router(ws_router, prefix="/ws", tags=["Live Score WebSockets"])

@app.on_event("startup")
async def startup_event():
    logger.info("Initializing database schemas & seeding default data...")
    try:
        await seed_db()
        logger.info("Database loaded and ready!")
    except Exception as e:
        logger.error(f"Database startup seeding failed: {str(e)}", exc_info=True)
    
    # Initialize RAG Service in the background so uvicorn starts serving instantly
    try:
        import asyncio
        from app.services.rag import rag_service
        asyncio.create_task(rag_service.initialize_async())
        logger.info("Background RAG index initialization task spawned.")
    except Exception as e:
        logger.error(f"Failed to spawn background RAG initialization task: {str(e)}")

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
