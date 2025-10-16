"""Tests for research agents."""

import pytest
import asyncio
from graph.state import create_initial_state, ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.writer import writer_agent
from agents.reviewer import reviewer_agent


@pytest.fixture
def sample_state():
    """Create a sample research state."""
    return create_initial_state(
        task="Analyze AI trends in healthcare",
        industry="Healthcare AI"
    )


@pytest.mark.asyncio
async def test_planner_agent(sample_state):
    """Test planner agent creates valid research plan."""
    result = await planner_agent.plan_research(sample_state)
    
    assert "outline" in result
    assert "subtopics" in result
    assert "next_action" in result
    assert result["next_action"] == "researcher"
    
    # Check outline structure
    outline = result["outline"]
    assert "sections" in outline
    assert "search_queries" in outline
    assert len(outline["search_queries"]) > 0


@pytest.mark.asyncio
async def test_researcher_agent():
    """Test researcher agent performs searches."""
    state = create_initial_state(
        task="Electric vehicle market analysis",
        industry="Electric Vehicles"
    )
    
    # Add search queries to metadata
    state["metadata"] = {
        "search_queries": [
            "electric vehicle market size 2024",
            "EV industry trends",
        ]
    }
    
    result = await researcher_agent.conduct_research(state)
    
    assert "search_results" in result
    assert "research_data" in result
    assert "sources" in result
    assert len(result["search_results"]) > 0


@pytest.mark.asyncio
async def test_writer_agent():
    """Test writer agent generates report."""
    state = create_initial_state(
        task="Fintech industry analysis",
        industry="Financial Technology"
    )
    
    # Add mock research data
    state["research_data"] = {
        "sections": [
            {
                "title": "Market Overview",
                "findings": ["Finding 1", "Finding 2"],
                "statistics": ["Stat 1"],
                "trends": ["Trend 1"],
            }
        ],
        "key_takeaways": ["Takeaway 1", "Takeaway 2"],
    }
    
    state["sources"] = [
        {"title": "Source 1", "url": "https://example.com/1"},
        {"title": "Source 2", "url": "https://example.com/2"},
    ]
    
    result = await writer_agent.write_report(state)
    
    assert "draft" in result
    assert len(result["draft"]) > 1000  # Should be substantial
    assert "next_action" in result


@pytest.mark.asyncio
async def test_reviewer_agent():
    """Test reviewer agent provides feedback."""
    state = create_initial_state(
        task="Renewable energy analysis",
        industry="Renewable Energy"
    )
    
    # Add a draft report
    state["draft"] = """
    # Renewable Energy Industry Report
    
    ## Executive Summary
    This report analyzes the renewable energy sector...
    
    ## Market Overview
    The renewable energy market is growing rapidly...
    """
    
    result = await reviewer_agent.review_report(state)
    
    assert "review_feedback" in result or "next_action" in result
    assert result["next_action"] in ["revisor", "publisher"]


def test_state_creation():
    """Test initial state creation."""
    state = create_initial_state(
        task="Test task",
        industry="Test industry"
    )
    
    assert state["task"] == "Test task"
    assert state["industry"] == "Test industry"
    assert state["revision_count"] == 0
    assert state["should_continue"] == True
    assert state["next_action"] == "planner"


@pytest.mark.asyncio
async def test_full_workflow_integration():
    """Integration test for complete workflow."""
    from graph.workflow import research_workflow
    
    # Use a simple, quick research task
    result = await research_workflow.run(
        task="Brief overview of AI in education",
        industry="EdTech"
    )
    
    assert "final_report" in result
    assert len(result["final_report"]) > 0
    assert "sources" in result