import asyncio
import json
import logging
from datetime import datetime, timezone
from sqlalchemy import select
from app.tasks.celery_app import celery_app
from app.database.session import async_session_maker
from app.models.match import Match
from app.models.news import News
from app.services.sports.factory import SportsAdapterFactory
from app.services.news import news_service
from app.api.v1.websocket import manager

logger = logging.getLogger("ArenalAI.tasks")

def run_async(coro):
    """Helper to run async coroutines inside synchronous Celery workers."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)

@celery_app.task(name="sync_live_scores")
def sync_live_scores():
    """Background task to fetch live scores and broadcast changes via WebSockets."""
    logger.info("Running background live scores sync...")
    
    async def _sync():
        async with async_session_maker() as db:
            result = await db.execute(
                select(Match).filter(Match.status == "live")
            )
            live_matches = result.scalars().all()
            
            for match in live_matches:
                adapter = SportsAdapterFactory.get_default_adapter_for_sport(match.sport)
                # Fetch fresh status/scores
                live_data = await adapter.get_live_score(str(match.id))
                
                match.score = live_data.get("score", match.score)
                match.win_probability = live_data.get("win_probability", match.win_probability)
                
                # Update momentum timeline simulating real-time activity
                if not match.momentum_data:
                    match.momentum_data = []
                minute_index = len(match.momentum_data) * 5 + 5
                match.momentum_data.append({
                    "minute" if match.sport == "football" else "over": minute_index,
                    "value": int(match.win_probability * 100 - 50)
                })
                
                db.add(match)
                await db.flush()
                
                # Broadcast real-time score updates to all active WebSockets
                broadcast_payload = {
                    "type": "live_score_update",
                    "match_id": str(match.id),
                    "score": match.score,
                    "win_probability": match.win_probability,
                    "momentum_data": match.momentum_data
                }
                await manager.broadcast(json.dumps(broadcast_payload))
                
            await db.commit()
            
    run_async(_sync())

@celery_app.task(name="fetch_news_articles")
def fetch_news_articles():
    """Background task to simulate sports news aggregation & clustering."""
    logger.info("Running news articles crawler ingest...")
    
    async def _ingest():
        async with async_session_maker() as db:
            # Check if we already have the main news items to prevent spamming
            news_mock_feeds = [
                {
                    "title": "Breaking: Messi scores stunning free-kick in MLS match",
                    "content": "Lionel Messi scored a stunning 94th-minute free-kick to secure three points for Inter Miami in their MLS match. Fans erupted in celebration as Messi guided the ball into the top-right corner. Inter Miami coach praised the legendary striker.",
                    "source": "ESPN Soccer",
                    "category": "Football",
                    "published_at": datetime.now(timezone.utc)
                },
                {
                    "title": "Messi's late strike wins it for Inter Miami against Charlotte FC",
                    "content": "Inter Miami secures a late victory thanks to Lionel Messi's classic free-kick execution. The Argentinian captain curls it over the wall to register another spectacular game-winning goal. Opponents could only watch in awe.",
                    "source": "Miami Herald",
                    "category": "Football",
                    "duplicate_group_id": "group_messi_free_kick_mls",
                    "published_at": datetime.now(timezone.utc)
                }
            ]
            
            for article in news_mock_feeds:
                # Deduplicate by title search
                result = await db.execute(
                    select(News).filter(News.title == article["title"])
                )
                if not result.scalar_one_or_none():
                    await news_service.ingest_article(db, article)
                    
            await db.commit()
            
    run_async(_ingest())
