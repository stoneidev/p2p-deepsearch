"""State management for the research workflow."""

from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class ResearchState(TypedDict):
    """State for the research workflow.
    
    This maintains all information throughout the multi-agent process.
    """
    
    # Core research data
    task: str  # Original research query
    industry: str  # Target industry
    focus_areas: List[str]  # Specific areas to research
    
    # Messages between agents
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Research outline
    outline: Dict[str, Any]  # Research plan from planner
    subtopics: List[str]  # Generated subtopics
    
    # Collected data
    search_results: List[Dict[str, Any]]  # Raw search results
    research_data: Dict[str, Any]  # Organized research data
    sources: List[Dict[str, str]]  # Source citations
    
    # Draft and review cycle
    draft: str  # Current draft report
    review_feedback: List[str]  # Feedback from reviewer
    revision_count: int  # Number of revisions made
    
    # Final output
    final_report: str  # Completed research report
    metadata: Dict[str, Any]  # Report metadata
    
    # Control flow
    next_action: str  # Next agent to call
    should_continue: bool  # Whether to continue iterating


def create_initial_state(task: str, industry: str) -> ResearchState:
    """Create initial research state.
    
    Args:
        task: Research query
        industry: Target industry
        
    Returns:
        Initial state dictionary
    """
    return ResearchState(
        task=task,
        industry=industry,
        focus_areas=[],
        messages=[],
        outline={},
        subtopics=[],
        search_results=[],
        research_data={},
        sources=[],
        draft="",
        review_feedback=[],
        revision_count=0,
        final_report="",
        metadata={},
        next_action="planner",
        should_continue=True,
    )