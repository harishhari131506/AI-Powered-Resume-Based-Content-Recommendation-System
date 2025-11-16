"""
Agent 1: Skill Extractor
Analyzes resume text and extracts technical skills using Gemini API.
"""
from typing import List, Dict
import logging
from utils.gemini_client import GeminiClient
import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class SkillExtractorAgent:
    """Agent responsible for extracting skills from resumes."""
    
    def __init__(self, gemini_client: GeminiClient, chroma_client=None):
        """
        Initialize the skill extractor agent.
        
        Args:
            gemini_client: Instance of GeminiClient
            chroma_client: ChromaDB client (optional)
        """
        self.gemini = gemini_client
        self.chroma_client = chroma_client
        
        # Initialize ChromaDB collection for skills
        if self.chroma_client:
            try:
                self.skills_collection = self.chroma_client.get_or_create_collection(
                    name="user_skills",
                    metadata={"description": "User skills and expertise"}
                )
            except Exception as e:
                logger.warning(f"Could not initialize ChromaDB collection: {str(e)}")
                self.skills_collection = None
        else:
            self.skills_collection = None
    
    def extract_skills(self, resume_text: str, user_preferences: List[str] = None) -> Dict:
        """
        Extract technical skills from resume text.
        
        Args:
            resume_text: The extracted resume text
            user_preferences: Additional user-specified preferences
            
        Returns:
            Dictionary containing extracted skills, suggested preferences, and metadata
        """
        logger.info("Starting skill extraction...")
        
        # Extract core skills using Gemini
        skills = self.gemini.extract_skills(resume_text)
        
        if not skills:
            logger.warning("No skills extracted from resume")
            return {
                "skills": [],
                "suggested_preferences": [],
                "user_preferences": user_preferences or [],
                "total_skills": 0,
                "status": "failed"
            }
        
        logger.info(f"Extracted {len(skills)} skills: {', '.join(skills[:5])}...")
        
        # Generate suggested preferences based on skills
        suggested_preferences = self.gemini.suggest_preferences(skills)
        
        # Store skills in ChromaDB if available
        if self.skills_collection:
            try:
                # Store each skill as a document
                self.skills_collection.add(
                    documents=skills,
                    metadatas=[{"type": "skill", "source": "resume"} for _ in skills],
                    ids=[f"skill_{i}" for i in range(len(skills))]
                )
                logger.info("Skills stored in ChromaDB")
            except Exception as e:
                logger.warning(f"Could not store skills in ChromaDB: {str(e)}")
        
        return {
            "skills": skills,
            "suggested_preferences": suggested_preferences,
            "user_preferences": user_preferences or [],
            "total_skills": len(skills),
            "status": "success"
        }
    
    def get_all_interests(self, extraction_result: Dict) -> List[str]:
        """
        Combine all interests: skills + user preferences + suggested preferences.
        
        Args:
            extraction_result: Result from extract_skills method
            
        Returns:
            Combined list of all interests
        """
        all_interests = extraction_result.get("skills", []).copy()
        
        # Add user preferences if any
        if extraction_result.get("user_preferences"):
            all_interests.extend(extraction_result["user_preferences"])
        
        return list(set(all_interests))  # Remove duplicates

