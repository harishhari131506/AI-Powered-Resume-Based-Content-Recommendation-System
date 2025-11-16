"""
Agent 4: Curator
Selects final recommendations with diversity and quality considerations.
"""
from typing import List, Dict
import logging
from utils.gemini_client import GeminiClient

logger = logging.getLogger(__name__)


class CuratorAgent:
    """Agent responsible for curating final recommendations."""
    
    def __init__(self, gemini_client: GeminiClient, chroma_client=None):
        """
        Initialize the curator agent.
        
        Args:
            gemini_client: Instance of GeminiClient
            chroma_client: ChromaDB client (optional)
        """
        self.gemini = gemini_client
        self.chroma_client = chroma_client
        
        # Initialize ChromaDB collection for content items
        if self.chroma_client:
            try:
                self.content_collection = self.chroma_client.get_or_create_collection(
                    name="content_items",
                    metadata={"description": "Recommended content items"}
                )
            except Exception as e:
                logger.warning(f"Could not initialize ChromaDB collection: {str(e)}")
                self.content_collection = None
        else:
            self.content_collection = None
    
    def curate_recommendations(self, evaluated_items: List[Dict]) -> Dict:
        """
        Select final 5 recommendations with diversity and quality.
        
        Args:
            evaluated_items: List of evaluated content items
            
        Returns:
            Dictionary with curated recommendations and metadata
        """
        logger.info(f"Curating recommendations from {len(evaluated_items)} items...")
        
        if not evaluated_items:
            logger.warning("No evaluated items to curate")
            return {
                "recommendations": [],
                "total_curated": 0,
                "status": "no_items"
            }
        
        # Use Gemini to intelligently select diverse, high-quality items
        curated = self.gemini.curate_recommendations(evaluated_items)
        
        if not curated:
            logger.warning("Curation failed, falling back to top 5 by score")
            # Fallback: just take top 5 by score
            sorted_items = sorted(
                evaluated_items,
                key=lambda x: x.get("overall_score", 0),
                reverse=True
            )
            curated = sorted_items[:5]
            
            # Format fallback items
            curated = [
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "source": item.get("source", "article"),
                    "summary": item.get("snippet", item.get("reasoning", ""))[:100],
                    "why_recommended": "High relevance score",
                    "score": item.get("overall_score", 0)
                }
                for item in curated
            ]
        
        logger.info(f"Successfully curated {len(curated)} recommendations")
        
        # Store recommendations in ChromaDB if available
        if self.content_collection and curated:
            try:
                self.content_collection.add(
                    documents=[f"{item['title']} {item.get('summary', '')}" for item in curated],
                    metadatas=[{
                        "title": item["title"],
                        "url": item["url"],
                        "source": item["source"],
                        "score": float(item.get("score", 0))
                    } for item in curated],
                    ids=[f"rec_{i}" for i in range(len(curated))]
                )
                logger.info("Recommendations stored in ChromaDB")
            except Exception as e:
                logger.warning(f"Could not store recommendations in ChromaDB: {str(e)}")
        
        return {
            "recommendations": curated,
            "total_curated": len(curated),
            "status": "success"
        }
    
    def add_metadata(self, recommendations: List[Dict]) -> List[Dict]:
        """
        Add additional metadata to recommendations.
        
        Args:
            recommendations: List of curated recommendations
            
        Returns:
            Enhanced recommendations with metadata
        """
        for i, rec in enumerate(recommendations):
            rec["id"] = f"rec_{i}"
            rec["rank"] = i + 1
            
            # Add source icon/type
            if rec.get("source") == "video":
                rec["source_icon"] = "🎥"
                rec["source_type"] = "Video"
            else:
                rec["source_icon"] = "📄"
                rec["source_type"] = "Article"
        
        return recommendations

