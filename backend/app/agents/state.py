from typing import List, Dict, Any, TypedDict, Optional
from app.schemas.chat import Message

class AgentState(TypedDict):
    query: str
    history: List[Message]
    messages: List[Dict[str, str]]
    next_agent: str
    agent_steps: List[Dict[str, Any]]
    answer: str
    recommended_charts: List[str]
