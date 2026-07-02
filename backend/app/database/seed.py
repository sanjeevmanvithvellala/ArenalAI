import asyncio
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import engine, async_session_maker
from app.models.base import Base
from app.models.user import User
from app.models.player import Player
from app.models.team import Team
from app.models.match import Match
from app.models.prediction import Prediction
from app.models.news import News
from app.core.security import get_password_hash

async def seed_db():
    print("Initializing database tables...")
    async with engine.begin() as conn:
        # Create all tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
    
    async with async_session_maker() as db:
        # Check if users already seeded
        result = await db.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            print("Database already contains data, skipping seed.")
            return

        print("Seeding admin and test users...")
        admin_user = User(
            id=uuid.uuid4(),
            email="admin@arenalai.com",
            hashed_password=get_password_hash("adminpassword123"),
            role="admin"
        )
        test_user = User(
            id=uuid.uuid4(),
            email="user@arenalai.com",
            hashed_password=get_password_hash("userpassword123"),
            role="user"
        )
        db.add_all([admin_user, test_user])

        print("Seeding teams...")
        # Football Teams
        mci = Team(
            id=uuid.uuid4(),
            name="Manchester City",
            sport="football",
            country="England",
            statistics={
                "win_pct": 74.5,
                "goals_scored": 96,
                "goals_conceded": 34,
                "possession_avg": 62.4,
                "pass_accuracy": 89.2,
                "expected_goals": 88.3,
                "home_win_pct": 82.0,
                "away_win_pct": 67.0
            },
            ai_insights="Manchester City dominates possession and relies heavily on structured positional play, high xG creation, and defensive pressing recovery."
        )
        ars = Team(
            id=uuid.uuid4(),
            name="Arsenal",
            sport="football",
            country="England",
            statistics={
                "win_pct": 71.0,
                "goals_scored": 89,
                "goals_conceded": 29,
                "possession_avg": 58.1,
                "pass_accuracy": 86.5,
                "expected_goals": 80.1,
                "home_win_pct": 78.0,
                "away_win_pct": 64.0
            },
            ai_insights="Arsenal possesses a highly structured defense combined with quick wing transitions, excelling at set-pieces and counter-pressing."
        )
        
        # Cricket Teams
        rcb = Team(
            id=uuid.uuid4(),
            name="Royal Challengers Bengaluru",
            sport="cricket",
            country="India",
            statistics={
                "win_pct": 48.0,
                "highest_score": 263,
                "lowest_score": 49,
                "home_win_pct": 45.0,
                "away_win_pct": 51.0,
                "batting_average": 28.4,
                "bowling_economy": 8.85
            },
            ai_insights="RCB has historically fielded dominant batting line-ups but struggles with bowling depth, leading to high-scoring encounters at the M. Chinnaswamy Stadium."
        )
        srh = Team(
            id=uuid.uuid4(),
            name="Sunrisers Hyderabad",
            sport="cricket",
            country="India",
            statistics={
                "win_pct": 53.0,
                "highest_score": 287,
                "lowest_score": 96,
                "home_win_pct": 60.0,
                "away_win_pct": 46.0,
                "batting_average": 26.8,
                "bowling_economy": 8.32
            },
            ai_insights="Sunrisers Hyderabad features an explosive batting unit capable of setting record totals, supported by a versatile spin-and-pace attack."
        )
        db.add_all([mci, ars, rcb, srh])

        print("Seeding players...")
        # Football Players
        haaland = Player(
            id=uuid.uuid4(),
            name="Erling Haaland",
            sport="football",
            country="Norway",
            position="Forward",
            career_stats={
                "matches": 98,
                "goals": 90,
                "assists": 15,
                "shots_per_90": 4.1,
                "conversion_rate": 22.4,
                "expected_goals_avg": 0.95
            },
            recent_form=[8.2, 7.5, 9.0, 6.8, 8.5],
            strengths=["Positioning", "Finishing", "Physical strength", "Acceleration"],
            weaknesses=["Link-up play", "Defensive pressing output"],
            ai_summary="Erling Haaland is one of the most prolific goalscorers in world football, combining immense size, speed, and elite box instincts."
        )
        saka = Player(
            id=uuid.uuid4(),
            name="Bukayo Saka",
            sport="football",
            country="England",
            position="Winger",
            career_stats={
                "matches": 170,
                "goals": 48,
                "assists": 38,
                "shots_per_90": 2.3,
                "conversion_rate": 12.1,
                "key_passes_per_90": 2.5
            },
            recent_form=[7.8, 8.1, 7.2, 8.4, 7.9],
            strengths=["Dribbling", "Key passes", "Decision making", "Work rate"],
            weaknesses=["Right-foot usability", "Tackling"],
            ai_summary="Bukayo Saka is Arsenal's creative hub on the right wing, highly consistent, showing top-tier intelligence, progressive carrying, and scoring output."
        )
        
        # Cricket Players
        kohli = Player(
            id=uuid.uuid4(),
            name="Virat Kohli",
            sport="cricket",
            country="India",
            position="Batsman",
            career_stats={
                "ipl_matches": 252,
                "ipl_runs": 8004,
                "ipl_strike_rate": 131.97,
                "ipl_average": 38.67,
                "ipl_hundreds": 8,
                "ipl_fifties": 55
            },
            recent_form=[78, 42, 101, 12, 64],
            strengths=["Cover drive", "Running between wickets", "Chase mastery", "Consistency"],
            weaknesses=["Spin in early overs", "Outside off-stump deliveries"],
            ai_summary="Virat Kohli is the highest run-scorer in IPL history, legendary for his match-winning run chases, impeccable fitness, and high conversion rates."
        )
        cummins = Player(
            id=uuid.uuid4(),
            name="Pat Cummins",
            sport="cricket",
            country="Australia",
            position="Bowler / All-rounder",
            career_stats={
                "ipl_matches": 58,
                "ipl_wickets": 65,
                "ipl_economy": 8.54,
                "ipl_runs": 480,
                "ipl_strike_rate": 145.2
            },
            recent_form=[15, 82, 0, 31, 10], # recent runs/wickets details (wickets/runs mixed, e.g. [2/24, 1/35])
            strengths=["Leadership", "Hard lengths", "Lower-order hitting", "Tactical adjustments"],
            weaknesses=["High economy on flat tracks"],
            ai_summary="Pat Cummins is a world-class fast bowler and highly tactical captain who led Sunrisers Hyderabad to the IPL 2024 finals."
        )
        db.add_all([haaland, saka, kohli, cummins])

        print("Seeding matches...")
        now = datetime.now(timezone.utc)
        
        # Live Football Match
        live_footy = Match(
            id=uuid.uuid4(),
            home_team_id=mci.id,
            away_team_id=ars.id,
            sport="football",
            match_time=now - timedelta(minutes=45),
            status="live",
            score="2 - 1",
            momentum_data=[
                {"minute": 10, "value": 15},
                {"minute": 20, "value": 25},
                {"minute": 30, "value": -10},
                {"minute": 40, "value": 35}
            ],
            win_probability=0.68
        )
        
        # Upcoming Football Match
        upcoming_footy = Match(
            id=uuid.uuid4(),
            home_team_id=ars.id,
            away_team_id=mci.id,
            sport="football",
            match_time=now + timedelta(days=2),
            status="upcoming",
            score="0 - 0",
            momentum_data=[],
            win_probability=0.45
        )

        # Completed Cricket Match
        completed_cricket = Match(
            id=uuid.uuid4(),
            home_team_id=rcb.id,
            away_team_id=srh.id,
            sport="cricket",
            match_time=now - timedelta(days=3),
            status="completed",
            score="RCB 187/6 (20) vs SRH 186/5 (20)",
            momentum_data=[
                {"over": 5, "value": 10},
                {"over": 10, "value": -20},
                {"over": 15, "value": 5},
                {"over": 20, "value": 45}
            ],
            win_probability=1.00 # RCB won
        )
        
        # Upcoming Cricket Match
        upcoming_cricket = Match(
            id=uuid.uuid4(),
            home_team_id=srh.id,
            away_team_id=rcb.id,
            sport="cricket",
            match_time=now + timedelta(days=1),
            status="upcoming",
            score="0/0 - 0/0",
            momentum_data=[],
            win_probability=0.52
        )
        
        db.add_all([live_footy, upcoming_footy, completed_cricket, upcoming_cricket])
        await db.flush() # Flush to get IDs for prediction references

        print("Seeding predictions...")
        pred1 = Prediction(
            id=uuid.uuid4(),
            match_id=upcoming_footy.id,
            winner_predicted="Manchester City",
            player_of_match="Erling Haaland",
            highest_scorer="Erling Haaland",
            expected_goals_home=1.45,
            expected_goals_away=1.85,
            confidence_score=0.62,
            explanation="Manchester City's home advantage and superior squad depth place them slightly ahead. Haaland's recent form of 5 goals in 3 matches makes him the most likely scorer against Arsenal's low-block defence."
        )
        pred2 = Prediction(
            id=uuid.uuid4(),
            match_id=upcoming_cricket.id,
            winner_predicted="Sunrisers Hyderabad",
            player_of_match="Pat Cummins",
            highest_scorer="Travis Head",
            confidence_score=0.58,
            explanation="Sunrisers Hyderabad has an exceptional win-rate when batting first at home. RCB's bowling line-up is susceptible to early boundaries, giving SRH's openers a tactical edge."
        )
        db.add_all([pred1, pred2])

        print("Seeding news intelligence...")
        news1 = News(
            id=uuid.uuid4(),
            title="Virat Kohli hits historic 8th IPL century against Rajasthan Royals",
            content="Virat Kohli scored a magnificent 113 runs off 72 balls to record his eighth century in modern IPL history. Despite the stellar innings, Royal Challengers Bengaluru suffered a defeat as RR chased down the target with 5 balls to spare. Virat expressed satisfaction with his hitting form but lamented the bowling line-up execution.",
            summary="Virat Kohli scored his 8th IPL century, scoring 113 off 72 balls, but RCB lost to RR by 6 wickets.",
            source="ESPN Cricinfo",
            url="https://espncricinfo.com/kohli-8th-century-rr",
            duplicate_group_id="group_kohli_rr_century_2025",
            category="Cricket",
            is_important=True
        )
        news2 = News(
            id=uuid.uuid4(),
            title="Kohli's record-breaking ton in vain as RR secure top spot in IPL standings",
            content="Rajasthan Royals defeated Royal Challengers Bengaluru in Jaipur, overshadowing Virat Kohli's brilliant unbeaten 113. Jos Buttler countered with a century of his own, securing victory for RR. Analysts praise Kohli's consistency but criticize RCB's middle-order strike rate support.",
            summary="Jos Buttler's century countered Virat Kohli's 113*, leading Rajasthan Royals to a 6-wicket victory over RCB.",
            source="Cricbuzz",
            url="https://cricbuzz.com/kohli-buttler-jaipur-battle",
            duplicate_group_id="group_kohli_rr_century_2025",
            category="Cricket",
            is_important=False
        )
        news3 = News(
            id=uuid.uuid4(),
            title="Erling Haaland score brace as Manchester City beat Chelsea 2-0",
            content="Manchester City kicked off their Premier League title defense with a comfortable 2-0 win at Stamford Bridge. Erling Haaland marked his milestone appearance by scoring two goals, exhibiting extreme clinical efficiency under pressure. Guardiola praised Haaland's shape and defensive press involvement.",
            summary="Manchester City defeated Chelsea 2-0 in Premier League opener, with Erling Haaland scoring both goals.",
            source="Sky Sports",
            url="https://skysports.com/mancity-chelsea-2025",
            duplicate_group_id="group_haaland_chelsea_brace",
            category="Football",
            is_important=True
        )
        db.add_all([news1, news2, news3])

        await db.commit()
        print("Database seeding completed successfully!")

if __name__ == "__main__":
    asyncio.run(seed_db())
