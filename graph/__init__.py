"""LangGraph Workflow.

This package contains the LangGraph-based workflow that orchestrates
all research agents in a coordinated multi-agent system.

The workflow follows this pattern:

    Planner → Researcher → Writer → Reviewer → Revisor → Publisher
                                         ↓           ↑
                                         └───────────┘
                                      (revision loop)

Components:
    - ResearchState: TypedDict defining the state structure
    - create_initial_state: Factory function for initial state
    - ResearchWorkflow: Main workflow class
    - research_workflow: Global workflow instance

Usage:
    from graph import research_workflow
    
    result = await research_workflow.run(
        task="Analyze AI trends in healthcare",
        industry="Healthcare AI"
    )
    
    print(result["final_report"])
"""

from .state import ResearchState, create_initial_state
from .workflow import research_workflow

__all__ = [
    "ResearchState",
    "create_initial_state",
    "research_workflow",
]

__version__ = "1.0.0"