import logging
from typing import Dict, Any
from app.agents.state import AgentState
from app.core.config import settings

logger = logging.getLogger("ArenalAI.agents.coordinator")

class CoordinatorAgent:
    async def run(self, state: AgentState) -> Dict[str, Any]:
        query = state["query"].lower().strip()
        logger.info(f"Coordinator evaluating query: '{query}'")
        
        # Add steps log
        steps = state.get("agent_steps", [])
        
        # Routing Decision Logic
        next_agent = "search" # Default fallback
        reason = "General query matched. Routing to Search agent."
        
        if any(kw in query for kw in ["news", "headline", "story", "stories", "injury", "transfer"]):
            next_agent = "news"
            reason = "News intelligence identified. Routing to News Agent."
        elif any(kw in query for kw in ["predict", "winner", "prediction", "forecast", "xg", "confidence"]):
            next_agent = "prediction"
            reason = "Prediction keywords identified. Routing to Prediction Agent."
        elif any(kw in query for kw in ["rules", "powerplay", "offside", "biography", "bio", "stadium", "ground"]):
            next_agent = "rag"
            reason = "Sports rulebook/ground facts identified. Routing to RAG Agent."
        elif any(kw in query for kw in ["runs", "runs in", "most runs", "strike rate", "average", "goals", "stat", "stats", "compare", "kohli", "williamson", "messi", "saka", "haaland"]):
            next_agent = "stats"
            reason = "Statistical metrics identified. Routing to Stats Agent."
            
        steps.append({
            "agent": "Coordinator",
            "action": f"Route to {next_agent.upper()} Agent",
            "details": reason
        })
        
        return {
            "next_agent": next_agent,
            "agent_steps": steps
        }

coordinator_agent = CoordinatorAgent()
