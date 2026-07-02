import logging
from typing import Dict, Any
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.agents.state import AgentState
from app.database.session import async_session_maker
from app.models.match import Match
from app.services.prediction import prediction_service

logger = logging.getLogger("ArenalAI.agents.prediction")

class PredictionAgent:
    async def run(self, state: AgentState) -> Dict[str, Any]:
        query = state["query"].lower().strip()
        logger.info(f"Prediction Agent evaluating: '{query}'")
        
        steps = state.get("agent_steps", [])
        charts = []
        answer = ""
        
        async with async_session_maker() as db:
            # Query upcoming matches
            result = await db.execute(
                select(Match)
                .filter(Match.status == "upcoming")
                .options(selectinload(Match.home_team), selectinload(Match.away_team))
            )
            matches = result.scalars().all()
            
            # Find matching match
            selected_match = None
            if matches:
                for match in matches:
                    if (match.home_team.name.lower().split()[-1] in query or 
                        match.away_team.name.lower().split()[-1] in query):
                        selected_match = match
                        break
                # Fallback to the first upcoming match if none matched query specifically
                if not selected_match:
                    selected_match = matches[0]
                    
            if selected_match:
                # Retrieve or generate prediction details
                prediction = await prediction_service.generate_prediction(db, selected_match)
                charts.append("momentum")
                
                answer = (
                    f"### AI Prediction Report: {selected_match.home_team.name} vs {selected_match.away_team.name}\n\n"
                    f"- **Predicted Winner:** **{prediction.winner_predicted}**\n"
                    f"- **Predicted Player of the Match:** {prediction.player_of_match}\n"
                    f"- **Predicted Top Scorer:** {prediction.highest_scorer}\n"
                )
                
                if prediction.expected_goals_home is not None:
                    answer += f"- **Expected Goals (xG):** {selected_match.home_team.name} ({prediction.expected_goals_home}) - ({prediction.expected_goals_away}) {selected_match.away_team.name}\n"
                    
                answer += (
                    f"- **AI Confidence Score:** `{prediction.confidence_score * 100:.1f}%`\n\n"
                    f"**Explanation:**\n{prediction.explanation}"
                )
            else:
                answer = "I currently don't see any upcoming matches scheduled in the database to generate predictions for."
                
        steps.append({
            "agent": "PredictionAgent",
            "action": "Trigger AI Prediction Engine",
            "details": "Calculated win percentages, xG expectations, and formatted the confidence score explanation."
        })
        
        return {
            "answer": answer,
            "recommended_charts": charts,
            "next_agent": "end",
            "agent_steps": steps
        }

prediction_agent = PredictionAgent()
