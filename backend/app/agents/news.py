import logging
from typing import Dict, Any
from app.agents.state import AgentState
from app.database.session import async_session_maker
from app.services.news import news_service

logger = logging.getLogger("ArenalAI.agents.news")

class NewsAgent:
    async def run(self, state: AgentState) -> Dict[str, Any]:
        query = state["query"].lower().strip()
        logger.info(f"News Agent evaluating: '{query}'")
        
        steps = state.get("agent_steps", [])
        
        category = None
        if "cricket" in query or "ipl" in query:
            category = "Cricket"
        elif "football" in query or "premier" in query:
            category = "Football"
            
        async with async_session_maker() as db:
            grouped_news = await news_service.get_latest_news_grouped(db, category=category)
            
            if grouped_news:
                answer = f"### News Intelligence Standings ({category or 'All Sports'})\n\n"
                for idx, group in enumerate(grouped_news[:5]):
                    primary = group.primary_news
                    importance_tag = " [🚨 CRITICAL EVENT]" if primary.is_important else ""
                    answer += f"**{idx+1}. {primary.title}**{importance_tag}\n"
                    answer += f"> *Source: {primary.source} | Published: {primary.published_at.strftime('%Y-%m-%d %H:%M')}*\n"
                    answer += f"> {primary.summary}\n"
                    
                    if group.duplicates:
                        duplicates_sources = ", ".join([f"[{d.source}]({d.url or '#'})" for d in group.duplicates])
                        answer += f"> *Also reported by:* {duplicates_sources}\n"
                    answer += "\n"
            else:
                answer = "I couldn't locate any recent news articles matching your search in our repository index."
                
        steps.append({
            "agent": "NewsAgent",
            "action": "News Ingestion Group Scan",
            "details": f"Queried and grouped duplicate stories from the news indexing repository."
        })
        
        return {
            "answer": answer,
            "next_agent": "end",
            "agent_steps": steps
        }

news_agent = NewsAgent()
