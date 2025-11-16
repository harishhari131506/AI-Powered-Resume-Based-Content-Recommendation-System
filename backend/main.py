"""
FastAPI Main Application
Content Recommendation System - Multi-Agent Pipeline
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import os
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
import time

# Import utilities
from utils.pdf_parser import PDFParser
from utils.gemini_client import GeminiClient

# Import agents
from agents.skill_extractor import SkillExtractorAgent
from agents.content_finder import ContentFinderAgent
from agents.evaluator import EvaluatorAgent
from agents.curator import CuratorAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Content Recommendation System",
    description="Resume-based personalized content recommendations using agentic AI workflow",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize API keys
API_KEY = os.getenv("API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CX_ID = os.getenv("GOOGLE_CX_ID")

if not API_KEY:
    logger.warning("API_KEY not found in environment variables")
if not GOOGLE_API_KEY:
    logger.warning("GOOGLE_API_KEY not found in environment variables")
if not GOOGLE_CX_ID:
    logger.warning("GOOGLE_CX_ID not found in environment variables")

# Initialize ChromaDB (local mode)
try:
    chroma_client = chromadb.Client(Settings(
        anonymized_telemetry=False,
        allow_reset=True
    ))
    logger.info("ChromaDB initialized successfully")
except Exception as e:
    logger.warning(f"ChromaDB initialization failed: {str(e)}")
    chroma_client = None

# Initialize clients and agents
gemini_client = GeminiClient(API_KEY) if API_KEY else None
pdf_parser = PDFParser()

# Global state to store user data (in production, use a database)
user_session = {
    "resume_text": None,
    "skills": [],
    "preferences": [],
    "suggested_preferences": [],
    "recommendations": []
}


# Pydantic models
class UploadResponse(BaseModel):
    """Response model for resume upload."""
    success: bool
    message: str
    resume_text: Optional[str] = None
    skills: List[str] = []
    suggested_preferences: List[str] = []
    total_skills: int = 0


class RecommendationsResponse(BaseModel):
    """Response model for recommendations."""
    success: bool
    recommendations: List[Dict[str, Any]]
    processing_time: float
    total_recommendations: int
    agent_logs: Dict[str, Any]


class FeedbackRequest(BaseModel):
    """Request model for user feedback."""
    recommendation_id: str
    action: str  # 'like', 'dislike', 'save'


class PreferencesRequest(BaseModel):
    """Request model for updating user preferences."""
    preferences: List[str]


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI Content Recommendation System",
        "status": "running",
        "endpoints": {
            "upload": "/api/upload-resume",
            "recommendations": "/api/recommendations",
            "feedback": "/api/feedback",
            "preferences": "/api/preferences"
        }
    }


@app.post("/api/upload-resume", response_model=UploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    preferences: Optional[str] = Form(None)
):
    """
    Upload and process resume PDF.
    
    Args:
        file: PDF file upload
        preferences: Optional comma-separated user preferences
        
    Returns:
        Extracted skills and suggested preferences
    """
    logger.info(f"Received resume upload: {file.filename}")
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")
    
    try:
        # Read file content
        pdf_bytes = await file.read()
        
        # Validate PDF
        if not pdf_parser.validate_pdf(pdf_bytes):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
        # Extract text
        resume_text = pdf_parser.extract_text_from_pdf(pdf_bytes)
        
        if not resume_text:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF. Please ensure the PDF contains readable text.")
        
        logger.info(f"Extracted {len(resume_text)} characters from resume")
        
        # Parse user preferences
        user_preferences = []
        if preferences:
            user_preferences = [p.strip() for p in preferences.split(',') if p.strip()]
        
        # Initialize skill extractor agent
        if not gemini_client:
            raise HTTPException(status_code=500, detail="Gemini API not configured")
        
        skill_extractor = SkillExtractorAgent(gemini_client, chroma_client)
        
        # Extract skills
        extraction_result = skill_extractor.extract_skills(resume_text, user_preferences)
        
        if extraction_result["status"] != "success":
            raise HTTPException(status_code=500, detail="Failed to extract skills from resume")
        
        # Store in session
        user_session["resume_text"] = resume_text
        user_session["skills"] = extraction_result["skills"]
        user_session["preferences"] = extraction_result["user_preferences"]
        user_session["suggested_preferences"] = extraction_result["suggested_preferences"]
        
        return UploadResponse(
            success=True,
            message="Resume processed successfully",
            resume_text=resume_text[:500],  # Return first 500 chars
            skills=extraction_result["skills"],
            suggested_preferences=extraction_result["suggested_preferences"],
            total_skills=extraction_result["total_skills"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing resume: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")


@app.get("/api/recommendations", response_model=RecommendationsResponse)
async def get_recommendations():
    """
    Execute full agentic pipeline to get personalized recommendations.
    
    Returns:
        Curated list of 5 recommendations with metadata
    """
    start_time = time.time()
    logger.info("Starting recommendation pipeline...")
    
    # Check if user has uploaded resume
    if not user_session.get("skills"):
        raise HTTPException(status_code=400, detail="Please upload a resume first")
    
    try:
        # Get user skills
        skills = user_session["skills"]
        all_interests = skills + user_session.get("preferences", [])
        
        logger.info(f"Generating recommendations for {len(all_interests)} interests")
        
        # Initialize agents
        if not GOOGLE_API_KEY or not GOOGLE_CX_ID:
            raise HTTPException(status_code=500, detail="Google API credentials not configured")
        
        content_finder = ContentFinderAgent(GOOGLE_API_KEY, GOOGLE_CX_ID)
        evaluator = EvaluatorAgent(gemini_client)
        curator = CuratorAgent(gemini_client, chroma_client)
        
        agent_logs = {}
        
        # AGENT 2: Find content
        logger.info("Agent 2: Finding content...")
        content_items = content_finder.find_content(skills)
        agent_logs["content_finder"] = {
            "total_items_found": len(content_items),
            "status": "success" if content_items else "no_results"
        }
        
        if not content_items:
            raise HTTPException(status_code=404, detail="No content found for your skills")
        
        # AGENT 3: Evaluate content
        logger.info("Agent 3: Evaluating content...")
        evaluation_result = evaluator.evaluate_content(skills, content_items)
        agent_logs["evaluator"] = {
            "total_evaluated": evaluation_result.get("total_evaluated", 0),
            "average_score": evaluation_result.get("average_score", 0),
            "needs_retry": evaluation_result.get("needs_retry", False),
            "status": evaluation_result.get("status", "unknown")
        }
        
        # Self-correction loop: retry with alternative queries if needed
        if evaluation_result.get("needs_retry") and evaluation_result.get("average_score", 0) < 7.0:
            logger.info("Scores too low, generating alternative queries...")
            alternative_queries = gemini_client.generate_alternative_queries(skills)
            
            if alternative_queries:
                logger.info("Agent 2 (retry): Finding content with alternative queries...")
                content_items = content_finder.find_content(
                    skills,
                    use_alternative_queries=True,
                    alternative_queries=alternative_queries
                )
                
                if content_items:
                    logger.info("Agent 3 (retry): Re-evaluating content...")
                    evaluation_result = evaluator.evaluate_content(skills, content_items)
                    agent_logs["retry_performed"] = True
                    agent_logs["evaluator"]["average_score_after_retry"] = evaluation_result.get("average_score", 0)
        
        # Get top items for curation
        top_items = evaluator.get_top_items(evaluation_result, top_n=10)
        
        # AGENT 4: Curate final recommendations
        logger.info("Agent 4: Curating final recommendations...")
        curation_result = curator.curate_recommendations(top_items)
        agent_logs["curator"] = {
            "total_curated": curation_result.get("total_curated", 0),
            "status": curation_result.get("status", "unknown")
        }
        
        if curation_result.get("status") != "success" or not curation_result.get("recommendations"):
            raise HTTPException(status_code=500, detail="Failed to curate recommendations")
        
        # Add metadata to recommendations
        recommendations = curator.add_metadata(curation_result["recommendations"])
        
        # Store in session
        user_session["recommendations"] = recommendations
        
        processing_time = time.time() - start_time
        logger.info(f"Pipeline completed in {processing_time:.2f} seconds")
        
        return RecommendationsResponse(
            success=True,
            recommendations=recommendations,
            processing_time=round(processing_time, 2),
            total_recommendations=len(recommendations),
            agent_logs=agent_logs
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in recommendation pipeline: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")


@app.post("/api/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit user feedback on recommendations.
    
    Args:
        feedback: Feedback data (recommendation_id and action)
        
    Returns:
        Success status
    """
    logger.info(f"Received feedback: {feedback.action} for {feedback.recommendation_id}")
    
    # Validate action
    if feedback.action not in ['like', 'dislike', 'save']:
        raise HTTPException(status_code=400, detail="Invalid action. Must be 'like', 'dislike', or 'save'")
    
    try:
        # Store feedback in ChromaDB if available
        if chroma_client:
            try:
                feedback_collection = chroma_client.get_or_create_collection(
                    name="user_feedback",
                    metadata={"description": "User feedback on recommendations"}
                )
                
                feedback_collection.add(
                    documents=[feedback.recommendation_id],
                    metadatas=[{"action": feedback.action}],
                    ids=[f"feedback_{feedback.recommendation_id}_{feedback.action}"]
                )
                logger.info("Feedback stored in ChromaDB")
            except Exception as e:
                logger.warning(f"Could not store feedback in ChromaDB: {str(e)}")
        
        return {
            "success": True,
            "message": f"Feedback '{feedback.action}' recorded successfully"
        }
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")


@app.post("/api/preferences")
async def update_preferences(preferences_req: PreferencesRequest):
    """
    Update user preferences.
    
    Args:
        preferences_req: User preferences
        
    Returns:
        Success status
    """
    logger.info(f"Updating preferences: {preferences_req.preferences}")
    
    try:
        user_session["preferences"] = preferences_req.preferences
        
        return {
            "success": True,
            "message": "Preferences updated successfully",
            "preferences": preferences_req.preferences
        }
        
    except Exception as e:
        logger.error(f"Error updating preferences: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating preferences: {str(e)}")


@app.get("/api/session")
async def get_session():
    """Get current session data."""
    return {
        "has_resume": bool(user_session.get("resume_text")),
        "skills": user_session.get("skills", []),
        "preferences": user_session.get("preferences", []),
        "suggested_preferences": user_session.get("suggested_preferences", []),
        "has_recommendations": bool(user_session.get("recommendations"))
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

