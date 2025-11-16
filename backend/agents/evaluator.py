"""
Agent 3: Evaluator
Evaluates content items for relevance, depth, and recency using Gemini API.
"""
from typing import List, Dict
import logging
from utils.gemini_client import GeminiClient

logger = logging.getLogger(__name__)


class EvaluatorAgent:
    """Agent responsible for evaluating content quality and relevance."""
    
    def __init__(self, gemini_client: GeminiClient):
        """
        Initialize the evaluator agent.
        
        Args:
            gemini_client: Instance of GeminiClient
        """
        self.gemini = gemini_client
        self.score_threshold = 6.0
    
    def evaluate_content(self, skills: List[str], content_items: List[Dict]) -> Dict:
        """
        Evaluate all content items and determine if re-search is needed.
        
        Args:
            skills: List of user skills
            content_items: List of content items from ContentFinder
            
        Returns:
            Dictionary with evaluated items and metadata
        """
        logger.info(f"Evaluating {len(content_items)} content items...")
        
        if not content_items:
            logger.warning("No content items to evaluate")
            return {
                "evaluated_items": [],
                "average_score": 0.0,
                "needs_retry": True,
                "status": "no_content"
            }
        
        # Use Gemini to evaluate content
        evaluated_items = self.gemini.evaluate_content(skills, content_items)
        
        if not evaluated_items:
            logger.warning("Evaluation failed or returned no results")
            return {
                "evaluated_items": [],
                "average_score": 0.0,
                "needs_retry": True,
                "status": "evaluation_failed"
            }
        
        # Calculate statistics
        scores = [item.get("overall_score", 0) for item in evaluated_items]
        average_score = sum(scores) / len(scores) if scores else 0.0
        
        # Filter items above threshold
        quality_items = [item for item in evaluated_items if item.get("overall_score", 0) >= self.score_threshold]
        
        logger.info(f"Average score: {average_score:.2f}, Quality items: {len(quality_items)}/{len(evaluated_items)}")
        
        # Determine if retry is needed (average score too low)
        needs_retry = average_score < 7.0
        
        return {
            "evaluated_items": evaluated_items,
            "quality_items": quality_items,
            "average_score": average_score,
            "needs_retry": needs_retry,
            "total_evaluated": len(evaluated_items),
            "status": "success"
        }
    
    def get_top_items(self, evaluation_result: Dict, top_n: int = 10) -> List[Dict]:
        """
        Get top N items by score.
        
        Args:
            evaluation_result: Result from evaluate_content method
            top_n: Number of top items to return
            
        Returns:
            List of top scoring items
        """
        evaluated_items = evaluation_result.get("evaluated_items", [])
        
        # Sort by overall_score descending
        sorted_items = sorted(
            evaluated_items,
            key=lambda x: x.get("overall_score", 0),
            reverse=True
        )
        
        return sorted_items[:top_n]

