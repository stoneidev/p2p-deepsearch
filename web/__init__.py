"""Web interface package.

This package provides a FastAPI-based web interface for the
Industry Research Multi-Agent System.

Features:
    - RESTful API for research job management
    - Background task processing
    - Job status tracking
    - Report download in multiple formats
    - Modern web UI

Usage:
    # Start the web server
    python web/app.py
    
    # Or using uvicorn directly
    uvicorn web.app:app --reload --host 0.0.0.0 --port 8000

API Endpoints:
    POST   /api/research          - Create new research job
    GET    /api/research/{id}     - Get job status
    GET    /api/jobs              - List all jobs
    GET    /api/report/{id}       - Download report
    DELETE /api/research/{id}     - Delete job
    GET    /api/health            - Health check
    GET    /api/config            - Get configuration

Web Interface:
    GET    /                      - Main web interface
    GET    /static/*              - Static files (CSS, JS, images)

Example:
    >>> # Create research job via API
    >>> import requests
    >>> 
    >>> response = requests.post(
    ...     "http://localhost:8000/api/research",
    ...     json={
    ...         "task": "Analyze AI trends",
    ...         "industry": "Healthcare AI",
    ...         "research_depth": "deep",
    ...         "max_iterations": 3
    ...     }
    ... )
    >>> 
    >>> job_id = response.json()["job_id"]
    >>> print(f"Job created: {job_id}")
"""

__version__ = "1.0.0"
__all__ = ["app"]