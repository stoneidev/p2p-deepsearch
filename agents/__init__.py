"""Industry Research Agents.

This package contains all the specialized agents used in the
multi-agent research system:

- PlannerAgent: Creates research plans and generates search queries
- ResearcherAgent: Conducts web searches and analyzes results
- WriterAgent: Compiles research into comprehensive reports
- ReviewerAgent: Reviews reports for quality and completeness
- RevisorAgent: Coordinates the revision process
- PublisherAgent: Publishes reports in multiple formats
"""

from .planner import planner_agent
from .researcher import researcher_agent
from .writer import writer_agent
from .reviewer import reviewer_agent
from .revisor import revisor_agent
from .publisher import publisher_agent

__all__ = [
    "planner_agent",
    "researcher_agent",
    "writer_agent",
    "reviewer_agent",
    "revisor_agent",
    "publisher_agent",
]

__version__ = "1.0.0"