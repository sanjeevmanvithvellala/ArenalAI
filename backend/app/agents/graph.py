from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.coordinator import coordinator_agent
from app.agents.stats import stats_agent
from app.agents.prediction import prediction_agent
from app.agents.news import news_agent
from app.agents.rag import rag_agent
from app.agents.search import search_agent

# Define the StateGraph
workflow = StateGraph(AgentState)

# Add all nodes
workflow.add_node("coordinator", coordinator_agent.run)
workflow.add_node("stats", stats_agent.run)
workflow.add_node("prediction", prediction_agent.run)
workflow.add_node("news", news_agent.run)
workflow.add_node("rag", rag_agent.run)
workflow.add_node("search", search_agent.run)

# Set entry point
workflow.set_entry_point("coordinator")

# Routing logic
def route_next(state: AgentState):
    next_node = state.get("next_agent", "search")
    if next_node == "end":
        return END
    return next_node

# Add conditional routing
workflow.add_conditional_edges(
    "coordinator",
    route_next,
    {
        "stats": "stats",
        "prediction": "prediction",
        "news": "news",
        "rag": "rag",
        "search": "search",
        "end": END
    }
)

# Connect specialist nodes directly to END
workflow.add_edge("stats", END)
workflow.add_edge("prediction", END)
workflow.add_edge("news", END)
workflow.add_edge("rag", END)
workflow.add_edge("search", END)

# Compile the graph
agent_graph = workflow.compile()
