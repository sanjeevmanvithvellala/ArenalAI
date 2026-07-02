from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.news import News
from app.repositories.news import news_repository
from app.schemas.news import NewsGroupResponse

class NewsService:
    async def get_latest_news_grouped(
        self, db: AsyncSession, *, category: str = None, skip: int = 0, limit: int = 50
    ) -> List[NewsGroupResponse]:
        """Fetch news and group duplicate articles under a primary article."""
        news_items = await news_repository.get_latest_news(db, category=category, skip=skip, limit=limit)
        
        grouped: Dict[str, List[News]] = {}
        ungrouped: List[News] = []
        
        for item in news_items:
            if item.duplicate_group_id:
                if item.duplicate_group_id not in grouped:
                    grouped[item.duplicate_group_id] = []
                grouped[item.duplicate_group_id].append(item)
            else:
                ungrouped.append(item)
                
        results: List[NewsGroupResponse] = []
        
        # Process grouped items
        for group_id, items in grouped.items():
            # The earliest or flagged 'important' item becomes primary
            items_sorted = sorted(items, key=lambda x: (not x.is_important, x.published_at))
            primary = items_sorted[0]
            duplicates = items_sorted[1:]
            results.append(
                NewsGroupResponse(
                    group_id=group_id,
                    primary_news=primary,
                    duplicates=duplicates
                )
            )
            
        # Process ungrouped items as singletons
        for item in ungrouped:
            # Check if there is another similarity-based clustering candidate
            # For simplicity, we create a fake group_id for singletons
            results.append(
                NewsGroupResponse(
                    group_id=f"single_{item.id}",
                    primary_news=item,
                    duplicates=[]
                )
            )
            
        # Sort groups by primary news publication time (newest first)
        results.sort(key=lambda x: x.primary_news.published_at, reverse=True)
        return results

    async def ingest_article(self, db: AsyncSession, article_in: Dict[str, Any]) -> News:
        """Process news input, auto-summarize, cluster, and save."""
        content = article_in.get("content", "")
        summary = article_in.get("summary")
        
        # Extractive summarization logic (first two sentences)
        if not summary:
            sentences = [s.strip() for s in content.split(".") if s.strip()]
            summary = ". ".join(sentences[:2]) + "." if len(sentences) > 0 else content
            
        # Highlight important events
        important_keywords = ["century", "brace", "ton", "injured", "sidelined", "signing", "transferred", "champions", "won"]
        content_lower = content.lower()
        is_important = any(kw in content_lower for kw in important_keywords)
        
        # Jaccard duplication fallback if not explicitly grouped
        title = article_in.get("title", "")
        duplicate_group_id = article_in.get("duplicate_group_id")
        
        if not duplicate_group_id:
            # Search database for articles published within last 48 hours to check for similarity
            # In a production context, this would use FAISS/Sentence Transformers vector searches
            # Let's generate a key based on shared title words
            title_words = set(w.lower() for w in title.split() if len(w) > 4)
            if title_words:
                latest = await news_repository.get_latest_news(db, limit=10)
                for item in latest:
                    item_words = set(w.lower() for w in item.title.split() if len(w) > 4)
                    intersection = title_words.intersection(item_words)
                    # If more than 3 keywords overlap, group them
                    if len(intersection) >= 3:
                        duplicate_group_id = item.duplicate_group_id or f"group_{item.id}"
                        # Ensure existing item is updated with the group ID
                        if not item.duplicate_group_id:
                            item.duplicate_group_id = duplicate_group_id
                            db.add(item)
                        break

        obj_in = {
            "title": title,
            "content": content,
            "summary": summary,
            "source": article_in.get("source", "Arenal News"),
            "url": article_in.get("url"),
            "duplicate_group_id": duplicate_group_id,
            "published_at": article_in.get("published_at"),
            "category": article_in.get("category", "General"),
            "is_important": is_important
        }
        
        return await news_repository.create(db, obj_in=obj_in)

news_service = NewsService()
