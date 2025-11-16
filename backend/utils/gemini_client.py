"""
Google Gemini API Client
Handles all interactions with Google's Gemini API.
"""
import google.generativeai as genai
import os
import json
import logging
from typing import Dict, List, Optional, Any
import time

logger = logging.getLogger(__name__)


class GeminiClient:
    """Wrapper for Google Gemini API operations."""
    
    def __init__(self, api_key: str):
        """
        Initialize Gemini client.
        
        Args:
            api_key: Google Gemini API key
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
    def generate_with_retry(self, prompt: str, max_retries: int = 3) -> Optional[str]:
        """
        Generate content with exponential backoff retry.
        
        Args:
            prompt: The prompt to send to Gemini
            max_retries: Maximum number of retry attempts
            
        Returns:
            Generated text or None if all retries fail
        """
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                logger.warning(f"Gemini API attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"All Gemini API retries failed: {str(e)}")
                    return None
        return None
    
    def extract_skills(self, resume_text: str) -> List[str]:
        """
        Extract technical skills from resume text.
        
        Args:
            resume_text: The extracted resume text
            
        Returns:
            List of extracted skills
        """
        prompt = f"""You are a technical skill extractor. Analyze this resume and extract 10-20 core technical skills, tools, frameworks, and areas of expertise.

Return ONLY a valid JSON array of strings. Do not include any markdown formatting, code blocks, or explanatory text.

Examples of skills to extract: programming languages (Python, JavaScript, Java), frameworks (React, Django, TensorFlow), tools (Docker, Kubernetes, Git), cloud platforms (AWS, Azure, GCP), databases (PostgreSQL, MongoDB), methodologies (Agile, CI/CD), and domain expertise (Machine Learning, DevOps, Data Science).

Resume text:
{resume_text}

Return format: ["Skill1", "Skill2", "Skill3", ...]"""

        response = self.generate_with_retry(prompt)
        if not response:
            return []
        
        try:
            # Clean response - remove markdown code blocks if present
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                # Extract content between code blocks
                lines = cleaned_response.split("\n")
                cleaned_response = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned_response
            
            skills = json.loads(cleaned_response)
            if isinstance(skills, list):
                return [str(skill) for skill in skills if skill]
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse skills JSON: {str(e)}, Response: {response}")
            return []
    
    def evaluate_content(self, skills: List[str], content_items: List[Dict]) -> List[Dict]:
        """
        Evaluate content items for relevance, depth, and recency.
        
        Args:
            skills: List of user skills
            content_items: List of content items to evaluate
            
        Returns:
            List of evaluated items with scores
        """
        if not content_items:
            return []
        
        # Limit to first 15 items to avoid token limits
        items_to_evaluate = content_items[:15]
        
        prompt = f"""You are a content quality evaluator for technical professionals.

Rate each content item on three criteria (0-10 scale):
1. Relevance to skills: How well does it match the user's technical skills?
   - Give BONUS points (+2) if content combines multiple skills from the user's list
   - Example: If user has Terraform, Kubernetes, AWS and article covers all 3, score should be 9-10
2. Technical depth: How deep and valuable is the technical content?
   - Prioritize practical tutorials and guides over theory
3. Recency: How recent and up-to-date is the content?
   - CRITICAL: Prefer content from 2024 (score 9-10)
   - Content from 2023 gets 7-8
   - Older content gets lower scores (5 or less)
   - If no date available, score 5

User's skills: {', '.join(skills)}

Content items to evaluate:
{json.dumps(items_to_evaluate, indent=2)}

Return ONLY a valid JSON array (no markdown, no code blocks) with format:
[{{
  "title": "content title",
  "url": "content url",
  "source": "source type",
  "relevance_score": 8,
  "depth_score": 7,
  "recency_score": 9,
  "overall_score": 8.0,
  "reasoning": "brief explanation mentioning which skills it covers and date"
}}]

Calculate overall_score with WEIGHTED formula:
overall_score = (relevance_score * 0.4) + (depth_score * 0.3) + (recency_score * 0.3)

This ensures recent, multi-skill content ranks highest!"""

        response = self.generate_with_retry(prompt)
        if not response:
            return []
        
        try:
            # Clean response
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                lines = cleaned_response.split("\n")
                cleaned_response = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned_response
            
            evaluated = json.loads(cleaned_response)
            if isinstance(evaluated, list):
                return evaluated
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse evaluation JSON: {str(e)}, Response: {response}")
            return []
    
    def curate_recommendations(self, evaluated_items: List[Dict]) -> List[Dict]:
        """
        Select final top recommendations from evaluated items.
        
        Args:
            evaluated_items: List of evaluated content items
            
        Returns:
            Final curated list of 5 recommendations
        """
        if not evaluated_items:
            return []
        
        prompt = f"""You are a learning curator. From these evaluated content items, select exactly 5 items that:
1. Have the highest overall scores (prioritize 8.0+)
2. Cover diverse topics (avoid repetition)
3. Prefer items that combine multiple skills together
4. Are from reputable sources (avoid documentation sites)
5. Prioritize recent content (2024 content strongly preferred)
6. Provide maximum learning value

IMPORTANT: Favor articles that teach integration of multiple technologies over single-skill tutorials.

Evaluated items:
{json.dumps(evaluated_items, indent=2)}

Return ONLY a valid JSON array (no markdown, no code blocks) with exactly 5 items in format:
[{{
  "title": "content title",
  "url": "content url",
  "source": "article/video",
  "summary": "brief summary in max 50 words highlighting what skills it combines",
  "why_recommended": "why this is recommended - mention specific skills it covers",
  "score": 8.5
}}]

Prioritize in this order: Multi-skill + Recent > Single-skill Recent > Multi-skill Older"""

        response = self.generate_with_retry(prompt)
        if not response:
            return []
        
        try:
            # Clean response
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                lines = cleaned_response.split("\n")
                cleaned_response = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned_response
            
            curated = json.loads(cleaned_response)
            if isinstance(curated, list):
                return curated[:5]  # Ensure exactly 5
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse curation JSON: {str(e)}, Response: {response}")
            return []
    
    def generate_alternative_queries(self, skills: List[str]) -> List[str]:
        """
        Generate alternative search queries when initial results are poor.
        
        Args:
            skills: List of user skills
            
        Returns:
            List of alternative search queries
        """
        prompt = f"""The initial search results for these technical skills had low quality.
Generate 5 alternative search queries that would find better technical content (articles, tutorials, papers).

Skills: {', '.join(skills)}

Return ONLY a valid JSON array of strings (no markdown, no code blocks):
["search query 1", "search query 2", ...]"""

        response = self.generate_with_retry(prompt)
        if not response:
            return []
        
        try:
            # Clean response
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                lines = cleaned_response.split("\n")
                cleaned_response = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned_response
            
            queries = json.loads(cleaned_response)
            if isinstance(queries, list):
                return [str(q) for q in queries if q]
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse alternative queries JSON: {str(e)}, Response: {response}")
            return []
    
    def suggest_preferences(self, skills: List[str]) -> List[str]:
        """
        Suggest content preferences based on extracted skills.
        
        Args:
            skills: List of user skills
            
        Returns:
            List of suggested preference categories
        """
        prompt = f"""Based on these technical skills, suggest 8-10 content preference categories that would be relevant for personalized recommendations.

Skills: {', '.join(skills)}

Examples of categories: "Advanced Python tutorials", "Cloud Architecture patterns", "Machine Learning research papers", "DevOps best practices", "Frontend frameworks", "System design", "API development", "Data visualization"

Return ONLY a valid JSON array of strings (no markdown, no code blocks):
["preference 1", "preference 2", ...]"""

        response = self.generate_with_retry(prompt)
        if not response:
            return []
        
        try:
            # Clean response
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                lines = cleaned_response.split("\n")
                cleaned_response = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned_response
            
            preferences = json.loads(cleaned_response)
            if isinstance(preferences, list):
                return [str(p) for p in preferences if p]
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse preferences JSON: {str(e)}, Response: {response}")
            return []

