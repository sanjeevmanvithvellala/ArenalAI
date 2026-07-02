import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.agents.graph import agent_graph
from app.models.saved_search import SavedSearch
from app.schemas.chat import Message, ChatRequest, ChatResponse

class ChatService:
    async def process_chat_message(
        self, db: AsyncSession, user_id: Optional[uuid.UUID], chat_in: ChatRequest
    ) -> ChatResponse:
        # Initialize LangGraph state
        initial_state = {
            "query": chat_in.query,
            "history": chat_in.history,
            "messages": [{"role": m.role, "content": m.content} for m in chat_in.history],
            "next_agent": "",
            "agent_steps": [],
            "answer": "",
            "recommended_charts": []
        }
        
        # Execute LangGraph orchestration
        final_state = await agent_graph.ainvoke(initial_state)
        
        # Save query to user's saved searches history
        if user_id:
            db_search = SavedSearch(
                id=uuid.uuid4(),
                user_id=user_id,
                query=chat_in.query
            )
            db.add(db_search)
            await db.flush()

        return ChatResponse(
            answer=final_state.get("answer", "I encountered an error executing the query planner agent."),
            agent_steps=final_state.get("agent_steps", []),
            recommended_charts=final_state.get("recommended_charts", [])
        )

chat_service = ChatService()
