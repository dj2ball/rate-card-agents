"""
Main FastAPI application for Rate Card Generation System
"""
import asyncio
import logging
from typing import Dict, Optional, Any
from datetime import datetime
import os
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator import RateCardOrchestrator
from rag.vector_store import RateDataRAG
from data.mock_generator import MockRateDataGenerator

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
    title="AI-Powered Rate Card Research System",
    description="Multi-agent system for researching and generating contractor rate cards",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
orchestrator: Optional[RateCardOrchestrator] = None
vector_store: Optional[RateDataRAG] = None

# Request/Response models
class RateCardRequest(BaseModel):
    job_title: str = Field(..., description="Job title to research")
    location: str = Field(..., description="Location for the role")
    seniority: str = Field(..., description="Seniority level (Junior, Mid, Senior, etc.)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_title": "Senior Full Stack Developer",
                "location": "San Francisco",
                "seniority": "Senior"
            }
        }

class RateCardResponse(BaseModel):
    request_id: str
    job_title: str
    standardized_title: str
    location: str
    seniority: str
    hourly_rates: Dict[str, float]
    recommended_range: Dict[str, float]
    confidence_score: float
    market_insights: str
    similar_roles_analyzed: int
    core_skills: list
    job_family: str
    justification: str
    processing_time: float
    generated_at: str

class StatusResponse(BaseModel):
    status: str
    vector_store_stats: Dict[str, Any]
    active_workflows: int

class WorkflowStatusResponse(BaseModel):
    request_id: str
    status: str
    started_at: str
    completed_at: Optional[str]
    errors: list
    results_available: list

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    global orchestrator, vector_store
    
    logger.info("Starting Rate Card Generation System")
    
    # Check for required environment variables
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY not found in environment variables")
        raise ValueError("OPENAI_API_KEY must be set")
    
    # Initialize vector store first
    vector_store = RateDataRAG()
    await vector_store.initialize()
    
    # Initialize orchestrator (pass vector store to avoid creating duplicate)
    orchestrator = RateCardOrchestrator(vector_store=vector_store)
    await orchestrator.initialize()
    
    # Check if we already have data, if not load mock data
    stats = await vector_store.get_stats()
    if stats['total_points'] == 0:
        logger.info("Loading mock data into vector store")
        generator = MockRateDataGenerator()
        mock_data = generator.generate_rate_data(50)  # Reduced to 50 for faster startup
        
        # Add to vector store
        await vector_store.add_batch_rate_data(mock_data)
        
        stats = await vector_store.get_stats()
        logger.info(f"Vector store initialized with {stats['total_points']} data points")
    else:
        logger.info(f"Vector store already has {stats['total_points']} data points, skipping load")
    
    logger.info("System initialization complete")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Rate Card Generation System")
    
    if orchestrator:
        await orchestrator.communication_bus.stop()
        
    logger.info("Shutdown complete")

# API Endpoints
@app.get("/", response_model=StatusResponse)
async def root():
    """Get system status"""
    stats = await vector_store.get_stats() if vector_store else {}
    
    return StatusResponse(
        status="operational",
        vector_store_stats=stats,
        active_workflows=len(orchestrator.active_workflows) if orchestrator else 0
    )

@app.post("/generate-rate-card", response_model=RateCardResponse)
async def generate_rate_card(request: RateCardRequest, background_tasks: BackgroundTasks):
    """
    Generate a rate card for the specified job title and location
    """
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    try:
        logger.info(f"Generating rate card for: {request.job_title} in {request.location}")
        
        # Process rate card request
        result = await orchestrator.process_rate_card_request(
            job_title=request.job_title,
            location=request.location,
            seniority=request.seniority
        )
        
        # Clean up old workflow history in background
        background_tasks.add_task(
            orchestrator.communication_bus.clear_old_history,
            older_than_seconds=3600
        )
        
        return RateCardResponse(**result)
        
    except Exception as e:
        logger.error(f"Error generating rate card: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/workflow/{request_id}", response_model=WorkflowStatusResponse)
async def get_workflow_status(request_id: str):
    """Get the status of a specific workflow"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    status = await orchestrator.get_workflow_status(request_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return WorkflowStatusResponse(**status)

@app.post("/seed-data")
async def seed_additional_data(
    job_title: Optional[str] = None,
    location: Optional[str] = None,
    count: int = 50
):
    """Add additional mock data to the system"""
    if not vector_store:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    generator = MockRateDataGenerator()
    
    if job_title and location:
        # Generate targeted data
        mock_data = generator.generate_targeted_data(job_title, location, count)
    else:
        # Generate random data
        mock_data = generator.generate_rate_data(count)
    
    # Add to vector store
    ids = await vector_store.add_batch_rate_data(mock_data)
    
    return {
        "message": f"Added {len(ids)} rate data entries",
        "ids": ids[:10]  # Return first 10 IDs as sample
    }

@app.get("/search-rates")
async def search_rates(
    job_title: str,
    location: Optional[str] = None,
    limit: int = 20
):
    """Search for similar rates in the database"""
    if not vector_store:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    results = await vector_store.search_similar_roles(
        job_title=job_title,
        location=location,
        limit=limit
    )
    
    return {
        "count": len(results),
        "results": results
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "orchestrator": orchestrator is not None,
            "vector_store": vector_store is not None
        }
    }

# Main entry point
if __name__ == "__main__":
    import uvicorn
    
    # Get port from environment or default
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=port,
        log_level="info"
    )