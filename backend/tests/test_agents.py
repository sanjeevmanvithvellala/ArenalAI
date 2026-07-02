import pytest
from app.agents.coordinator import coordinator_agent
from app.agents.graph import agent_graph

@pytest.mark.asyncio
async def test_coordinator_agent_routing():
    # 1. Stats query
    state_stats = {
        "query": "Who scored the most runs in IPL?",
        "history": [],
        "messages": [],
        "next_agent": "",
        "agent_steps": []
    }
    result_stats = await coordinator_agent.run(state_stats)
    assert result_stats["next_agent"] == "stats"
    
    # 2. Prediction query
    state_pred = {
        "query": "Predict tomorrow's match between Chelsea and Man City",
        "history": [],
        "messages": [],
        "next_agent": "",
        "agent_steps": []
    }
    result_pred = await coordinator_agent.run(state_pred)
    assert result_pred["next_agent"] == "prediction"
    
    # 3. News query
    state_news = {
        "query": "What are the latest news updates regarding Virat Kohli?",
        "history": [],
        "messages": [],
        "next_agent": "",
        "agent_steps": []
    }
    result_news = await coordinator_agent.run(state_news)
    assert result_news["next_agent"] == "news"

@pytest.mark.asyncio
async def test_graph_invocation_flow(db):
    # Seed the database for agent execution
    from app.database.seed import seed_db
    await seed_db()

    # Test end-to-end routing to stats specialist
    initial_state = {
        "query": "What are the stats for IPL runs?",
        "history": [],
        "messages": [],
        "next_agent": "",
        "agent_steps": [],
        "answer": "",
        "recommended_charts": []
    }
    
    final_state = await agent_graph.ainvoke(initial_state)
    assert final_state["answer"] != ""
    assert len(final_state["agent_steps"]) > 0
