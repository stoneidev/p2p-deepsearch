"""LangGraph workflow for multi-agent research."""

from typing import Literal
from langgraph.graph import StateGraph, END
from graph.state import ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.writer import writer_agent
from agents.reviewer import reviewer_agent
from agents.revisor import revisor_agent
from agents.publisher import publisher_agent
from utils.logger import setup_logger


class ResearchWorkflow:
    """Multi-agent research workflow using LangGraph."""
    
    def __init__(self):
        """Initialize the workflow."""
        self.logger = setup_logger(name="research_workflow")
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.
        
        Returns:
            Compiled state graph
        """
        # Create workflow
        workflow = StateGraph(ResearchState)
        
        # Add nodes for each agent
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("researcher", self._researcher_node)
        workflow.add_node("writer", self._writer_node)
        workflow.add_node("reviewer", self._reviewer_node)
        workflow.add_node("revisor", self._revisor_node)
        workflow.add_node("publisher", self._publisher_node)
        
        # Set entry point
        workflow.set_entry_point("planner")
        
        # Add conditional edges for routing
        workflow.add_conditional_edges(
            "planner",
            self._router,
            {
                "researcher": "researcher",
                "end": END,
            }
        )
        
        workflow.add_conditional_edges(
            "researcher",
            self._router,
            {
                "writer": "writer",
                "end": END,
            }
        )
        
        workflow.add_conditional_edges(
            "writer",
            self._router,
            {
                "reviewer": "reviewer",
                "publisher": "publisher",
                "end": END,
            }
        )
        
        workflow.add_conditional_edges(
            "reviewer",
            self._router,
            {
                "revisor": "revisor",
                "publisher": "publisher",
                "end": END,
            }
        )
        
        workflow.add_conditional_edges(
            "revisor",
            self._router,
            {
                "writer": "writer",
                "end": END,
            }
        )
        
        workflow.add_conditional_edges(
            "publisher",
            self._router,
            {
                "end": END,
            }
        )
        
        # Compile the graph
        return workflow.compile()
    
    @staticmethod
    def _router(state: ResearchState) -> Literal[
        "planner", "researcher", "writer", "reviewer", "revisor", "publisher", "end"
    ]:
        """Route to the next agent based on state.
        
        Args:
            state: Current research state
            
        Returns:
            Next agent to execute
        """
        if not state.get("should_continue", True):
            return "end"
        
        next_action = state.get("next_action", "end")
        return next_action
    
    async def _planner_node(self, state: ResearchState) -> ResearchState:
        """Execute planner agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing planner agent")
        print("\n" + "="*60)
        print("📋 PLANNER AGENT")
        print("="*60)
        
        result = await planner_agent.plan_research(state)
        self.logger.info("Planner agent completed")
        return {**state, **result}
    
    async def _researcher_node(self, state: ResearchState) -> ResearchState:
        """Execute researcher agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing researcher agent")
        print("\n" + "="*60)
        print("🔬 RESEARCHER AGENT")
        print("="*60)
        
        result = await researcher_agent.conduct_research(state)
        self.logger.info("Researcher agent completed")
        return {**state, **result}
    
    async def _writer_node(self, state: ResearchState) -> ResearchState:
        """Execute writer agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing writer agent")
        print("\n" + "="*60)
        print("✍️  WRITER AGENT")
        print("="*60)
        
        result = await writer_agent.write_report(state)
        self.logger.info("Writer agent completed")
        return {**state, **result}
    
    async def _reviewer_node(self, state: ResearchState) -> ResearchState:
        """Execute reviewer agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing reviewer agent")
        print("\n" + "="*60)
        print("👀 REVIEWER AGENT")
        print("="*60)
        
        result = await reviewer_agent.review_report(state)
        self.logger.info("Reviewer agent completed")
        return {**state, **result}
    
    async def _revisor_node(self, state: ResearchState) -> ResearchState:
        """Execute revisor agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing revisor agent")
        print("\n" + "="*60)
        print("🔧 REVISOR AGENT")
        print("="*60)
        
        result = await revisor_agent.coordinate_revision(state)
        self.logger.info("Revisor agent completed")
        return {**state, **result}
    
    async def _publisher_node(self, state: ResearchState) -> ResearchState:
        """Execute publisher agent.
        
        Args:
            state: Current state
            
        Returns:
            Updated state
        """
        self.logger.info("Executing publisher agent")
        print("\n" + "="*60)
        print("📤 PUBLISHER AGENT")
        print("="*60)
        
        result = await publisher_agent.publish_report(state)
        self.logger.info("Publisher agent completed")
        return {**state, **result}
    
    async def run(self, task: str, industry: str) -> ResearchState:
        """Run the complete research workflow.
        
        Args:
            task: Research task/query
            industry: Target industry
            
        Returns:
            Final state with completed research
        """
        from graph.state import create_initial_state
        
        # Create initial state
        initial_state = create_initial_state(task, industry)
        
        self.logger.info(f"Starting research workflow for task: {task[:50]}...")
        self.logger.info(f"Target industry: {industry}")
        
        print("\n" + "🚀 " + "="*58)
        print(f"STARTING INDUSTRY RESEARCH")
        print("="*60)
        print(f"Task: {task}")
        print(f"Industry: {industry}")
        print("="*60)
        
        # Execute workflow
        self.logger.info("Executing workflow graph")
        final_state = await self.graph.ainvoke(initial_state)
        
        self.logger.info("Research workflow completed")
        print("\n" + "="*60)
        print("✅ RESEARCH COMPLETED")
        print("="*60)
        
        return final_state


# Global workflow instance
research_workflow = ResearchWorkflow()