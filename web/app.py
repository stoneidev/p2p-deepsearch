"""FastAPI web interface for the research agent."""

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from pathlib import Path
import asyncio
import uuid
from datetime import datetime

from graph.workflow import research_workflow
from config.settings import settings

app = FastAPI(
    title="Industry Research Multi-Agent System",
    description="AI-powered industry research using Claude and LangGraph",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# In-memory storage for research jobs (use Redis in production)
research_jobs: Dict[str, Dict[str, Any]] = {}


class ResearchRequest(BaseModel):
    """Request model for research."""
    task: str = Field(..., description="Research task or question")
    industry: str = Field(..., description="Target industry")
    max_iterations: Optional[int] = Field(default=3, ge=1, le=5)
    research_depth: Optional[str] = Field(default="deep", pattern="^(shallow|medium|deep)$")


class ResearchResponse(BaseModel):
    """Response model for research."""
    job_id: str
    status: str
    message: str


class JobStatus(BaseModel):
    """Job status model."""
    job_id: str
    status: str  # pending, running, completed, failed
    progress: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    result: Optional[Dict[str, Any]]
    error: Optional[str]


async def run_research_task(job_id: str, task: str, industry: str):
    """Background task to run research."""
    try:
        research_jobs[job_id]["status"] = "running"
        research_jobs[job_id]["progress"] = "Starting research..."
        
        # Run research workflow
        result = await research_workflow.run(task, industry)
        
        research_jobs[job_id]["status"] = "completed"
        research_jobs[job_id]["completed_at"] = datetime.now()
        research_jobs[job_id]["result"] = {
            "report": result.get("final_report", ""),
            "sources_count": len(result.get("sources", [])),
            "report_length": len(result.get("final_report", "")),
            "published_files": result.get("metadata", {}).get("published_files", []),
        }
        
    except Exception as e:
        research_jobs[job_id]["status"] = "failed"
        research_jobs[job_id]["error"] = str(e)
        research_jobs[job_id]["completed_at"] = datetime.now()


@app.get("/")
async def root():
    """Root endpoint - serve the web interface."""
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    
    return {
        "name": "Industry Research Multi-Agent System",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "create_research": "/api/research",
            "get_status": "/api/research/{job_id}",
            "list_jobs": "/api/jobs",
            "download_report": "/api/report/{job_id}",
        }
    }


@app.post("/api/research", response_model=ResearchResponse)
async def create_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks
):
    """Create a new research job.
    
    Args:
        request: Research request parameters
        background_tasks: FastAPI background tasks
        
    Returns:
        Research response with job ID
    """
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Create job record
    research_jobs[job_id] = {
        "job_id": job_id,
        "task": request.task,
        "industry": request.industry,
        "status": "pending",
        "progress": None,
        "created_at": datetime.now(),
        "completed_at": None,
        "result": None,
        "error": None,
    }
    
    # Update settings if provided
    if request.max_iterations:
        settings.max_iterations = request.max_iterations
    if request.research_depth:
        settings.research_depth = request.research_depth
    
    # Start background task
    background_tasks.add_task(
        run_research_task,
        job_id,
        request.task,
        request.industry
    )
    
    return ResearchResponse(
        job_id=job_id,
        status="pending",
        message="Research job created and queued for processing"
    )


@app.get("/api/research/{job_id}", response_model=JobStatus)
async def get_research_status(job_id: str):
    """Get research job status.
    
    Args:
        job_id: Job ID
        
    Returns:
        Job status information
    """
    if job_id not in research_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = research_jobs[job_id]
    
    return JobStatus(
        job_id=job["job_id"],
        status=job["status"],
        progress=job.get("progress"),
        created_at=job["created_at"],
        completed_at=job.get("completed_at"),
        result=job.get("result"),
        error=job.get("error"),
    )


@app.get("/api/jobs")
async def list_jobs(
    status: Optional[str] = None,
    limit: int = 10
):
    """List research jobs.
    
    Args:
        status: Filter by status (pending, running, completed, failed)
        limit: Maximum number of jobs to return
        
    Returns:
        List of jobs
    """
    jobs = list(research_jobs.values())
    
    # Filter by status if provided
    if status:
        jobs = [j for j in jobs if j["status"] == status]
    
    # Sort by creation time (newest first)
    jobs.sort(key=lambda x: x["created_at"], reverse=True)
    
    # Limit results
    jobs = jobs[:limit]
    
    return {
        "total": len(jobs),
        "jobs": jobs
    }


@app.get("/api/report/{job_id}")
async def download_report(
    job_id: str,
    format: str = "markdown"
):
    """Download research report.
    
    Args:
        job_id: Job ID
        format: Report format (markdown, pdf, docx)
        
    Returns:
        Report file
    """
    if job_id not in research_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = research_jobs[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job not completed. Current status: {job['status']}"
        )
    
    # Get published files
    published_files = job.get("result", {}).get("published_files", [])
    
    # Find file with requested format
    file_path = None
    for path in published_files:
        if path.endswith(f".{format}"):
            file_path = path
            break
    
    if not file_path or not Path(file_path).exists():
        raise HTTPException(
            status_code=404,
            detail=f"Report in {format} format not found"
        )
    
    return FileResponse(
        path=file_path,
        filename=Path(file_path).name,
        media_type="application/octet-stream"
    )


@app.delete("/api/research/{job_id}")
async def delete_job(job_id: str):
    """Delete a research job.
    
    Args:
        job_id: Job ID
        
    Returns:
        Deletion confirmation
    """
    if job_id not in research_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del research_jobs[job_id]
    
    return {"message": f"Job {job_id} deleted successfully"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_jobs": len([j for j in research_jobs.values() if j["status"] == "running"]),
        "total_jobs": len(research_jobs),
    }


@app.get("/api/config")
async def get_config():
    """Get current configuration."""
    return {
        "model": settings.claude_model,
        "max_tokens": settings.max_tokens,
        "max_iterations": settings.max_iterations,
        "research_depth": settings.research_depth,
        "output_formats": settings.output_formats,
    }


if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("Industry Research Multi-Agent System - Web Interface")
    print("=" * 60)
    print(f"Starting server on http://localhost:8000")
    print("=" * 60)
    
    uvicorn.run(
        "web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )