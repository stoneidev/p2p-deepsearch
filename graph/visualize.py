"""Workflow visualization utilities."""

from pathlib import Path
from typing import Optional


def visualize_workflow(output_path: Optional[str] = None) -> None:
    """Visualize the research workflow graph.
    
    This function generates a visual representation of the LangGraph workflow
    showing all agents and their connections.
    
    Args:
        output_path: Path to save the visualization image.
                    If None, displays in notebook or saves to default location.
    
    Example:
        >>> visualize_workflow("workflow.png")
    """
    try:
        from graph.workflow import research_workflow
        
        # Get the graph
        graph = research_workflow.graph
        
        # Generate mermaid diagram
        mermaid_code = graph.get_graph().draw_mermaid()
        
        print("Workflow Mermaid Diagram:")
        print("=" * 60)
        print(mermaid_code)
        print("=" * 60)
        
        # Try to generate PNG if graphviz is available
        try:
            png_data = graph.get_graph().draw_mermaid_png()
            
            if output_path:
                output_file = Path(output_path)
                output_file.parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, 'wb') as f:
                    f.write(png_data)
                print(f"\n✓ Workflow diagram saved to: {output_path}")
            else:
                # Try to display in notebook
                try:
                    from IPython.display import Image, display
                    display(Image(png_data))
                except ImportError:
                    # Save to default location
                    default_path = Path("output/workflow_diagram.png")
                    default_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(default_path, 'wb') as f:
                        f.write(png_data)
                    print(f"\n✓ Workflow diagram saved to: {default_path}")
                    
        except Exception as e:
            print(f"\nNote: Could not generate PNG diagram: {e}")
            print("Install graphviz for PNG output: pip install graphviz")
            
    except Exception as e:
        print(f"Error visualizing workflow: {e}")


def print_workflow_summary() -> None:
    """Print a text summary of the workflow."""
    
    summary = """
╔══════════════════════════════════════════════════════════════╗
║        Industry Research Multi-Agent Workflow                ║
╚══════════════════════════════════════════════════════════════╝

┌──────────────┐
│   Planner    │  ← Entry Point
│              │
│ • Creates research plan
│ • Generates search queries
│ • Defines sections
└──────┬───────┘
       │
       ↓
┌──────────────┐
│  Researcher  │
│              │
│ • Conducts web searches
│ • Analyzes results
│ • Organizes data
└──────┬───────┘
       │
       ↓
┌──────────────┐
│    Writer    │
│              │
│ • Drafts report
│ • Structures content
│ • Cites sources
└──────┬───────┘
       │
       ↓
┌──────────────┐
│   Reviewer   │
│              │
│ • Evaluates quality
│ • Provides feedback
│ • Approves or rejects
└──────┬───────┘
       │
       ├─ Approved ─────────┐
       │                    │
       ├─ Needs revision    │
       │                    ↓
       ↓              ┌──────────────┐
┌──────────────┐     │  Publisher   │
│   Revisor    │     │              │
│              │     │ • Exports MD
│ • Coordinates│     │ • Exports PDF
│   revision   │     │ • Exports DOCX
└──────┬───────┘     └──────────────┘
       │
       └──→ Back to Writer (with feedback)

Key Features:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Automatic quality review and revision cycles
• Parallel search query execution
• State management via LangGraph
• Configurable iteration limits (default: 3)
• Multiple output formats

Configuration:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• MAX_ITERATIONS: Control revision cycles
• RESEARCH_DEPTH: shallow/medium/deep
• MAX_SEARCH_RESULTS: Number of sources per query
"""
    
    print(summary)


def print_agent_details() -> None:
    """Print detailed information about each agent."""
    
    details = """
═══════════════════════════════════════════════════════════════
                    AGENT DETAILS
═══════════════════════════════════════════════════════════════

📋 PLANNER AGENT
───────────────────────────────────────────────────────────────
Role: Research planning and strategy
Input: Task description, target industry
Output: 
  • Research outline with 8 sections
  • 3-5 questions per section
  • 10-15 search queries
  • Priority topics list

Key Features:
  ✓ Industry-specific planning
  ✓ Structured research framework
  ✓ Comprehensive coverage


🔬 RESEARCHER AGENT
───────────────────────────────────────────────────────────────
Role: Information gathering and analysis
Input: Search queries from planner
Output:
  • Search results from 10-20 sources
  • Organized findings by section
  • Statistics and data points
  • Source citations

Key Features:
  ✓ Parallel search execution
  ✓ Automatic deduplication
  ✓ AI-powered analysis


✍️  WRITER AGENT
───────────────────────────────────────────────────────────────
Role: Report composition
Input: Organized research data
Output:
  • 3,000-5,000 word report
  • Professional structure
  • Cited sources
  • Executive summary

Key Features:
  ✓ Markdown formatting
  ✓ Data-driven insights
  ✓ Clear organization


👀 REVIEWER AGENT
───────────────────────────────────────────────────────────────
Role: Quality assurance
Input: Draft report
Output:
  • Quality score (1-10)
  • Specific feedback
  • Approval decision
  • Improvement suggestions

Evaluation Criteria:
  ✓ Completeness
  ✓ Accuracy
  ✓ Depth of analysis
  ✓ Citation quality
  ✓ Clarity
  ✓ Objectivity


🔧 REVISOR AGENT
───────────────────────────────────────────────────────────────
Role: Revision coordination
Input: Reviewer feedback
Output:
  • Incremented revision count
  • Routing back to writer

Key Features:
  ✓ Manages revision cycles
  ✓ Prevents infinite loops
  ✓ Tracks iterations


📤 PUBLISHER AGENT
───────────────────────────────────────────────────────────────
Role: Final output generation
Input: Approved report
Output:
  • Markdown file (.md)
  • PDF document (.pdf) *
  • Word document (.docx) *

Key Features:
  ✓ Multiple format support
  ✓ Metadata inclusion
  ✓ Source references
  ✓ Timestamped filenames

* Optional - requires additional libraries

═══════════════════════════════════════════════════════════════
"""
    
    print(details)


if __name__ == "__main__":
    print("Generating workflow visualization...")
    print()
    print_workflow_summary()
    print()
    print_agent_details()
    print()
    visualize_workflow()