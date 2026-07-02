import pytest
from app.services.sports.factory import SportsAdapterFactory
from app.services.sports.cricbuzz import CricbuzzAdapter
from app.services.sports.football import APIFootballAdapter

@pytest.mark.asyncio
async def test_sports_adapter_resolution():
    cric_adapter = SportsAdapterFactory.get_default_adapter_for_sport("cricket")
    assert isinstance(cric_adapter, CricbuzzAdapter)
    
    foot_adapter = SportsAdapterFactory.get_default_adapter_for_sport("football")
    assert isinstance(foot_adapter, APIFootballAdapter)
    
    resolved = SportsAdapterFactory.get_adapter("sportmonks")
    assert resolved is not None

@pytest.mark.asyncio
async def test_adapter_mock_fallback_scores():
    cric_adapter = CricbuzzAdapter()
    score_data = await cric_adapter.get_live_score("test_match_id")
    assert score_data["status"] == "completed"
    assert score_data["provider"] == "cricbuzz"
    assert "RCB" in score_data["score"]
