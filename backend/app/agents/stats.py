import logging
from typing import Dict, Any
from sqlalchemy import select
from app.agents.state import AgentState
from app.database.session import async_session_maker
from app.models.player import Player
from app.models.team import Team
from app.repositories.player import player_repository
from app.repositories.team import team_repository

logger = logging.getLogger("ArenalAI.agents.stats")

class StatsAgent:
    async def run(self, state: AgentState) -> Dict[str, Any]:
        query = state["query"].lower().strip()
        logger.info(f"Stats Agent processing: '{query}'")
        
        steps = state.get("agent_steps", [])
        recommended_charts = state.get("recommended_charts", [])
        
        answer = ""
        charts = []
        
        async with async_session_maker() as db:
            if "compare" in query:
                # Resolve player names
                resolved_players = []
                players = await player_repository.get_multi(db, limit=50)
                for player in players:
                    if player.name.lower().split()[-1] in query or player.name.lower().split()[0] in query:
                        resolved_players.append(player)
                        
                if len(resolved_players) >= 2:
                    p1, p2 = resolved_players[0], resolved_players[1]
                    charts.append("radar")
                    
                    answer = (
                        f"### Player Comparison: {p1.name} vs {p2.name}\n\n"
                        f"| Metric | {p1.name} ({p1.country}) | {p2.name} ({p2.country}) | Difference |\n"
                        f"| :--- | :---: | :---: | :---: |\n"
                    )
                    
                    p1_stats = p1.career_stats
                    p2_stats = p2.career_stats
                    all_keys = set(p1_stats.keys()).intersection(set(p2_stats.keys()))
                    
                    for key in all_keys:
                        v1 = p1_stats.get(key)
                        v2 = p2_stats.get(key)
                        if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
                            diff = round(v1 - v2, 2)
                            answer += f"| {key.replace('_', ' ').title()} | {v1} | {v2} | {diff} |\n"
                            
                    answer += f"\n\n**AI Analysis:** {p1.name} playing as {p1.position or 'Player'} shows distinct form patterns compared to {p2.name}. Refer to the Radar Chart below for visual overlay."
                else:
                    answer = "I found statistics for comparisons, but I couldn't match at least two seeded players in your query. Try querying 'Compare Kohli and Cummins'."
            
            elif "runs" in query or "ipl" in query:
                # Query top batsman
                result = await db.execute(
                    select(Player).filter(Player.sport == "cricket")
                )
                players = result.scalars().all()
                players_sorted = sorted(players, key=lambda x: x.career_stats.get("ipl_runs", 0), reverse=True)
                
                if players_sorted:
                    answer = "### IPL All-Time Run Scorers Leaderboard\n\n"
                    answer += "| Rank | Player | Country | Total IPL Runs | Strike Rate | Average |\n"
                    answer += "| :---: | :--- | :---: | :---: | :---: | :---: |\n"
                    for idx, p in enumerate(players_sorted[:5]):
                        stats = p.career_stats
                        answer += f"| {idx+1} | {p.name} | {p.country} | {stats.get('ipl_runs', 0)} | {stats.get('ipl_strike_rate', 0)} | {stats.get('ipl_average', 0)} |\n"
                else:
                    answer = "No cricket players found in database to extract IPL runs metrics."
                    
            elif "goals" in query or "messi" in query or "haaland" in query:
                # Query football metrics
                result = await db.execute(
                    select(Player).filter(Player.sport == "football")
                )
                players = result.scalars().all()
                players_sorted = sorted(players, key=lambda x: x.career_stats.get("goals", 0), reverse=True)
                
                if players_sorted:
                    answer = "### Football Goalscorers Stats\n\n"
                    answer += "| Player | Country | Position | Career Goals | Assists | Expected Goals (xG) |\n"
                    answer += "| :--- | :---: | :---: | :---: | :---: | :---: |\n"
                    for p in players_sorted[:5]:
                        stats = p.career_stats
                        answer += f"| {p.name} | {p.country} | {p.position} | {stats.get('goals', 0)} | {stats.get('assists', 0)} | {stats.get('expected_goals_avg', 0)} |\n"
                else:
                    answer = "No football statistics matches found."
            else:
                # Team analytics fallback
                result = await db.execute(select(Team))
                teams = result.scalars().all()
                if teams:
                    answer = "### Team Win Percentage & Possession Standings\n\n"
                    answer += "| Team | Sport | Country | Win % | Avg Possession % | Expected Goals (xG) |\n"
                    answer += "| :--- | :---: | :---: | :---: | :---: | :---: |\n"
                    for team in teams:
                        stats = team.statistics
                        answer += f"| {team.name} | {team.sport.title()} | {team.country} | {stats.get('win_pct')}% | {stats.get('possession_avg', 'N/A')}% | {stats.get('expected_goals', 'N/A')} |\n"
                else:
                    answer = "No team stats found."
                    
        steps.append({
            "agent": "StatsAgent",
            "action": "DB Repository Scan",
            "details": f"Analyzed database schemas and compiled statistical comparison table."
        })
        
        return {
            "answer": answer,
            "recommended_charts": charts,
            "next_agent": "end",
            "agent_steps": steps
        }

stats_agent = StatsAgent()
