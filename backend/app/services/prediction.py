import uuid
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.match import Match
from app.models.prediction import Prediction
from app.repositories.prediction import prediction_repository
from app.repositories.team import team_repository

class PredictionService:
    async def generate_prediction(self, db: AsyncSession, match: Match) -> Prediction:
        # Check if prediction already exists
        existing = await prediction_repository.get_by_match_id(db, match.id)
        if existing:
            return existing
            
        home_team = match.home_team
        away_team = match.away_team
        
        # Default starting values
        home_win_pct = 0.50
        confidence = 0.55
        explanation_bullets = []
        highest_scorer = "Unknown"
        player_of_match = "Unknown"
        expected_goals_home = None
        expected_goals_away = None

        if match.sport.lower() == "football":
            home_stats = home_team.statistics if home_team else {}
            away_stats = away_team.statistics if away_team else {}
            
            # Simple Poisson-like expected goals calculation
            home_xg = home_stats.get("expected_goals", 1.5) / 38.0 if home_stats.get("expected_goals") else 1.5
            away_xg = away_stats.get("expected_goals", 1.5) / 38.0 if away_stats.get("expected_goals") else 1.3
            
            # Incorporate home vs away win rates
            home_adv_pct = home_stats.get("home_win_pct", 50.0) / 100.0
            away_adv_pct = away_stats.get("away_win_pct", 50.0) / 100.0
            
            # Calculate final probabilities
            score_diff = home_adv_pct - away_adv_pct
            home_win_pct = 0.45 + (score_diff * 0.3)
            home_win_pct = max(0.1, min(0.9, home_win_pct))
            
            expected_goals_home = round(home_xg * 1.2, 2)
            expected_goals_away = round(away_xg * 0.9, 2)
            
            confidence = round(0.5 + abs(home_win_pct - 0.5), 2)
            
            highest_scorer = "Erling Haaland" if "City" in home_team.name or "City" in away_team.name else "Bukayo Saka"
            player_of_match = highest_scorer
            
            explanation_bullets.append(f"{home_team.name} has a home win rate of {home_stats.get('home_win_pct', 50)}%.")
            explanation_bullets.append(f"{away_team.name} has an away win rate of {away_stats.get('away_win_pct', 50)}%.")
            explanation_bullets.append(f"Model estimates expected goals (xG) at {expected_goals_home} vs {expected_goals_away}.")

        elif match.sport.lower() == "cricket":
            home_stats = home_team.statistics if home_team else {}
            away_stats = away_team.statistics if away_team else {}
            
            home_win_rate = home_stats.get("win_pct", 50.0) / 100.0
            away_win_rate = away_stats.get("win_pct", 50.0) / 100.0
            
            home_win_pct = 0.5 + (home_win_rate - away_win_rate)
            home_win_pct = max(0.1, min(0.9, home_win_pct))
            
            confidence = round(0.5 + abs(home_win_pct - 0.5), 2)
            
            highest_scorer = "Virat Kohli" if "Bengaluru" in home_team.name or "Bengaluru" in away_team.name else "Travis Head"
            player_of_match = "Pat Cummins" if "Hyderabad" in home_team.name else "Virat Kohli"
            
            explanation_bullets.append(f"{home_team.name} overall win rate stands at {home_stats.get('win_pct', 50)}%.")
            explanation_bullets.append(f"{away_team.name} overall win rate stands at {away_stats.get('win_pct', 50)}%.")
            explanation_bullets.append(f"Chinnaswamy pitch analysis favors heavy scoring with boundaries under {player_of_match}'s leadership.")

        explanation = " ".join(explanation_bullets) + f" Therefore, {home_team.name if home_win_pct > 0.5 else away_team.name} is favored to win."
        
        predicted_winner = home_team.name if home_win_pct > 0.5 else away_team.name

        obj_in = {
            "id": uuid.uuid4(),
            "match_id": match.id,
            "winner_predicted": predicted_winner,
            "player_of_match": player_of_match,
            "highest_scorer": highest_scorer,
            "expected_goals_home": expected_goals_home,
            "expected_goals_away": expected_goals_away,
            "confidence_score": confidence,
            "explanation": explanation
        }
        
        db_prediction = await prediction_repository.create(db, obj_in=obj_in)
        
        # Dynamically set match win probability based on prediction
        match.win_probability = home_win_pct
        db.add(match)
        
        return db_prediction

prediction_service = PredictionService()
