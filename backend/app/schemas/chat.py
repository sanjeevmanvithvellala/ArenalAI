from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    query: str
    history: List[Message] = []

class ChatResponse(BaseModel):
    answer: str
    agent_steps: List[Dict[str, Any]] = []
    recommended_charts: Optional[List[str]] = None  # e.g., ["radar", "momentum"]
