import logging
from typing import Dict, Any
from app.agents.state import AgentState
from app.services.rag import rag_service

logger = logging.getLogger("ArenalAI.agents.rag")

class RAGAgent:
    async def run(self, state: AgentState) -> Dict[str, Any]:
        query = state["query"]
        logger.info(f"RAG Agent retrieving for query: '{query}'")
        
        steps = state.get("agent_steps", [])
        
        # Query FAISS vector index (or keyword index fallback)
        retrieved_docs = await rag_service.retrieve(query, top_k=2)
        
        if retrieved_docs:
            answer = "### Knowledge Base RAG Search Results\n\n"
            answer += "Based on our indexed sports library, here is what I found:\n\n"
            
            for doc in retrieved_docs:
                answer += f"#### 📖 {doc['title']} ({doc['category']})\n"
                answer += f"{doc['content']}\n\n"
                
            answer += "*Context retrieved from FAISS local index database.*"
        else:
            answer = "I searched our ground and rulebook RAG documents, but didn't find any direct entries. Please try asking about 'Cricket Powerplay' or 'Offside rule'."
            
        steps.append({
            "agent": "RAGAgent",
            "action": f"Query FAISS / RAG Index",
            "details": f"Retrieved {len(retrieved_docs)} matching fact documents."
        })
        
        return {
            "answer": answer,
            "next_agent": "end",
            "agent_steps": steps
        }

rag_agent = RAGAgent()
