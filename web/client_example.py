"""Example client for the research API."""

import requests
import time
from typing import Optional


class ResearchClient:
    """Client for interacting with the research API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize client.
        
        Args:
            base_url: Base URL of the API server
        """
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
    
    def create_research(
        self,
        task: str,
        industry: str,
        research_depth: str = "deep",
        max_iterations: int = 3
    ) -> dict:
        """Create a new research job.
        
        Args:
            task: Research task description
            industry: Target industry
            research_depth: Research depth (shallow/medium/deep)
            max_iterations: Maximum review cycles
            
        Returns:
            Job information
        """
        response = requests.post(
            f"{self.api_url}/research",
            json={
                "task": task,
                "industry": industry,
                "research_depth": research_depth,
                "max_iterations": max_iterations
            }
        )
        response.raise_for_status()
        return response.json()
    
    def get_job_status(self, job_id: str) -> dict:
        """Get job status.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job status information
        """
        response = requests.get(f"{self.api_url}/research/{job_id}")
        response.raise_for_status()
        return response.json()
    
    def wait_for_completion(
        self,
        job_id: str,
        poll_interval: int = 3,
        timeout: int = 600
    ) -> dict:
        """Wait for job to complete.
        
        Args:
            job_id: Job ID
            poll_interval: Seconds between status checks
            timeout: Maximum seconds to wait
            
        Returns:
            Final job status
            
        Raises:
            TimeoutError: If job doesn't complete within timeout
        """
        start_time = time.time()
        
        while True:
            status = self.get_job_status(job_id)
            
            if status["status"] == "completed":
                return status
            elif status["status"] == "failed":
                raise Exception(f"Job failed: {status.get('error')}")
            
            elapsed = time.time() - start_time
            if elapsed > timeout:
                raise TimeoutError(f"Job didn't complete within {timeout} seconds")
            
            print(f"Status: {status['status']} - {status.get('progress', 'Processing...')}")
            time.sleep(poll_interval)
    
    def download_report(
        self,
        job_id: str,
        format: str = "markdown",
        output_file: Optional[str] = None
    ) -> bytes:
        """Download research report.
        
        Args:
            job_id: Job ID
            format: Report format (markdown/pdf/docx)
            output_file: Optional output file path
            
        Returns:
            Report content as bytes
        """
        response = requests.get(
            f"{self.api_url}/report/{job_id}",
            params={"format": format}
        )
        response.raise_for_status()
        
        content = response.content
        
        if output_file:
            with open(output_file, 'wb') as f:
                f.write(content)
            print(f"Report saved to: {output_file}")
        
        return content
    
    def list_jobs(self, status: Optional[str] = None, limit: int = 10) -> dict:
        """List research jobs.
        
        Args:
            status: Filter by status
            limit: Maximum number of jobs
            
        Returns:
            List of jobs
        """
        params = {"limit": limit}
        if status:
            params["status"] = status
        
        response = requests.get(f"{self.api_url}/jobs", params=params)
        response.raise_for_status()
        return response.json()
    
    def delete_job(self, job_id: str) -> dict:
        """Delete a research job.
        
        Args:
            job_id: Job ID
            
        Returns:
            Deletion confirmation
        """
        response = requests.delete(f"{self.api_url}/research/{job_id}")
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> dict:
        """Check API health.
        
        Returns:
            Health status
        """
        response = requests.get(f"{self.api_url}/health")
        response.raise_for_status()
        return response.json()


def main():
    """Example usage of the research client."""
    
    # Initialize client
    client = ResearchClient()
    
    # Check health
    print("Checking API health...")
    health = client.health_check()
    print(f"✓ API is {health['status']}")
    print()
    
    # Create research job
    print("Creating research job...")
    job = client.create_research(
        task="Analyze the electric vehicle market landscape and future trends",
        industry="Electric Vehicles",
        research_depth="medium",
        max_iterations=2
    )
    
    job_id = job["job_id"]
    print(f"✓ Job created: {job_id}")
    print(f"  Status: {job['status']}")
    print()
    
    # Wait for completion
    print("Waiting for research to complete...")
    try:
        result = client.wait_for_completion(job_id)
        print(f"✓ Research completed!")
        print(f"  Sources: {result['result']['sources_count']}")
        print(f"  Report length: {result['result']['report_length']:,} characters")
        print()
        
        # Download reports
        print("Downloading reports...")
        
        # Markdown
        client.download_report(job_id, "markdown", f"report_{job_id}.md")
        print("  ✓ Markdown report downloaded")
        
        # PDF (if available)
        try:
            client.download_report(job_id, "pdf", f"report_{job_id}.pdf")
            print("  ✓ PDF report downloaded")
        except Exception as e:
            print(f"  ⚠ PDF not available: {e}")
        
        # DOCX (if available)
        try:
            client.download_report(job_id, "docx", f"report_{job_id}.docx")
            print("  ✓ DOCX report downloaded")
        except Exception as e:
            print(f"  ⚠ DOCX not available: {e}")
        
        print()
        
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # List all jobs
    print("Listing recent jobs...")
    jobs = client.list_jobs(limit=5)
    print(f"Total jobs: {jobs['total']}")
    for job in jobs['jobs']:
        print(f"  • {job['task'][:50]}... - {job['status']}")


if __name__ == "__main__":
    main()