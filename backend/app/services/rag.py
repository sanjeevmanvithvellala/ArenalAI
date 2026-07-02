import os
import json
import logging
import threading
from typing import List, Dict, Any

logger = logging.getLogger("ArenalAI.rag")

# Check and try imports of ML libraries, otherwise fallback
use_ml_libraries = True
try:
    from sentence_transformers import SentenceTransformer
    import faiss
    import numpy as np
except ImportError:
    use_ml_libraries = False
    logger.warning("ML libraries (sentence-transformers or faiss) not found. Falling back to keyword-based RAG service.")

class RAGService:
    def __init__(self):
        self.documents = [
            {
                "id": "doc_cricket_powerplay",
                "title": "Cricket Powerplay Rules",
                "content": "In T20 cricket, the first 6 overs are the mandatory Powerplay. During this time, only two fielders are allowed outside the 30-yard circle. After the powerplay, up to 5 fielders can be stationed outside the circle.",
                "category": "Rules"
            },
            {
                "id": "doc_football_offside",
                "title": "Football Offside Rule",
                "content": "A player is in an offside position if they are nearer to the opponents' goal line than both the ball and the second-last opponent (usually the last defender) at the moment the ball is played to them.",
                "category": "Rules"
            },
            {
                "id": "doc_kohli_bio",
                "title": "Virat Kohli Biography",
                "content": "Virat Kohli is an Indian international cricketer and former captain of the national team. He plays as a right-handed batsman for RCB in the IPL. Born in Delhi on November 5, 1988, he is widely regarded as one of the greatest batsmen in cricket history.",
                "category": "Biography"
            },
            {
                "id": "doc_haaland_bio",
                "title": "Erling Haaland Biography",
                "content": "Erling Haaland is a Norwegian professional footballer who plays as a striker for Manchester City in the Premier League. Known for his speed, strength, and clinical finishing inside the box, he broke the Premier League single-season goalscoring record in his debut year.",
                "category": "Biography"
            },
            {
                "id": "doc_chinnaswamy_stadium",
                "title": "M. Chinnaswamy Stadium, Bengaluru",
                "content": "Located in Bengaluru, Karnataka, the M. Chinnaswamy Stadium is famous for its short boundary sizes (around 55-65 meters) and high altitude, making it a batsmen's paradise. High-scoring T20 matches are frequent here.",
                "category": "Grounds"
            },
            {
                "id": "doc_ipl_history",
                "title": "IPL Tournament History",
                "content": "The Indian Premier League (IPL) was founded in 2007 by the BCCI. It is the most-attended cricket league in the world. Mumbai Indians and Chennai Super Kings are historically the most successful franchises with 5 titles each.",
                "category": "Tournaments"
            }
        ]
        
        self.vector_db_ready = False
        self.model = None
        self.index = None
        self.is_loading = False
        self._lock = threading.Lock()

    def load_model(self):
        """Synchronously load model and build index (blocking call)."""
        if not use_ml_libraries:
            return
        
        with self._lock:
            if self.vector_db_ready or self.is_loading:
                return
            self.is_loading = True

        try:
            logger.info("Loading SentenceTransformer model 'all-MiniLM-L6-v2'...")
            model = SentenceTransformer("all-MiniLM-L6-v2")
            
            logger.info("Initializing FAISS vector database index...")
            texts = [doc["content"] for doc in self.documents]
            embeddings = model.encode(texts, convert_to_numpy=True)
            
            dimension = embeddings.shape[1]
            index = faiss.IndexFlatL2(dimension)
            index.add(embeddings.astype("float32"))
            
            with self._lock:
                self.model = model
                self.index = index
                self.vector_db_ready = True
            logger.info("Neural FAISS RAG index populated successfully!")
        except Exception as e:
            logger.error(f"Failed to initialize neural RAG index: {str(e)}. Reverting to keyword fallback.")
            with self._lock:
                self.vector_db_ready = False
        finally:
            with self._lock:
                self.is_loading = False

    async def initialize_async(self):
        """Asynchronously load model and build index in a separate thread to prevent blocking the event loop."""
        if not use_ml_libraries:
            return
        
        with self._lock:
            if self.is_loading or self.vector_db_ready:
                return
        
        import asyncio
        logger.info("Spawning background thread for SentenceTransformer initialization...")
        await asyncio.to_thread(self.load_model)

    def keyword_search(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        query_words = set(query.lower().split())
        scored_docs = []
        for doc in self.documents:
            doc_words = set(doc["title"].lower().split() + doc["content"].lower().split())
            overlap = query_words.intersection(doc_words)
            score = len(overlap) / len(query_words) if query_words else 0
            scored_docs.append((score, doc))
        
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for score, doc in scored_docs if score > 0][:top_k]

    async def retrieve(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        """Retrieve relevant context for a user prompt."""
        should_load = False
        with self._lock:
            if use_ml_libraries and not self.vector_db_ready and not self.is_loading:
                should_load = True
        
        if should_load:
            self.load_model()

        is_ready = False
        with self._lock:
            is_ready = self.vector_db_ready

        if not is_ready or not use_ml_libraries:
            return self.keyword_search(query, top_k=top_k)
            
        try:
            query_vector = self.model.encode([query], convert_to_numpy=True)
            distances, indices = self.index.search(query_vector.astype("float32"), top_k)
            
            results = []
            for i, idx in enumerate(indices[0]):
                if idx != -1 and idx < len(self.documents):
                    results.append(self.documents[idx])
            return results
        except Exception as e:
            logger.error(f"FAISS retrieve error: {str(e)}. Falling back to keyword search.")
            return self.keyword_search(query, top_k=top_k)

rag_service = RAGService()
