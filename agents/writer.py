"""Writer agent for report compilation."""

from typing import Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
from utils.logger import setup_logger
import json


class WriterAgent:
    """Agent responsible for writing the final research report."""
    
    def __init__(self):
        """Initialize the writer agent."""
        self.llm = ChatAnthropic(
            model=settings.claude_model,
            api_key=settings.anthropic_api_key,
            max_tokens=settings.max_tokens,
            temperature=0.7,  # Slightly higher for creative writing
        )
        self.logger = setup_logger(name="writer_agent")
        
    async def write_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Write comprehensive research report.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with report draft
        """
        try:
            research_data = state.get("research_data", {})
            review_feedback = state.get("review_feedback", [])
            previous_draft = state.get("draft", "")
            
            self.logger.info("Starting report writing process")
            self.logger.info(f"Research data sections: {len(research_data.get('sections', []))}")
            self.logger.info(f"Sources available: {len(state.get('sources', []))}")
            
            system_prompt = """You are an expert business analyst and technical writer specializing in industry reports.

Write a comprehensive, professional industry research report that is:
- Well-structured with clear sections and subsections
- Data-driven with specific statistics and facts
- Analytical with insights and implications
- Properly cited with sources
- Engaging and easy to read
- 3,000-5,000 words in length

Report Structure:
1. Executive Summary (200-300 words)
2. Introduction
3. Main Analysis Sections (based on research outline)
4. Key Findings and Insights
5. Strategic Implications
6. Future Outlook
7. Conclusion
8. References

Use markdown formatting with proper headers, bullet points, and emphasis.
Cite sources using [Source Title](URL) format throughout the report."""

            if review_feedback and previous_draft:
                user_message = f"""Revise the following report based on this feedback:

FEEDBACK:
{chr(10).join(f"- {fb}" for fb in review_feedback)}

PREVIOUS DRAFT:
{previous_draft}

RESEARCH DATA:
{json.dumps(research_data, indent=2)[:10000]}

Incorporate the feedback and improve the report while maintaining its structure and key insights."""
            else:
                user_message = f"""Write a comprehensive industry research report based on the following:

TASK: {state['task']}
INDUSTRY: {state['industry']}

RESEARCH DATA:
{json.dumps(research_data, indent=2)[:10000]}

SOURCES TO CITE:
{chr(10).join(f"- [{s['title']}]({s['url']})" for s in state.get('sources', [])[:20])}

Create a detailed, professional report that synthesizes all the research findings."""

            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]
            
            self.logger.info("Sending report writing request to Claude")
            print("✍️  Writing report...")
            response = await self.llm.ainvoke(messages)
            self.logger.info("Received report response from Claude")
            
            draft = response.content
            
            self.logger.info(f"Generated report draft: {len(draft)} characters")
            
            # Determine next action based on review cycle
            revision_count = state.get("revision_count", 0)
            
            if revision_count < settings.max_iterations:
                next_action = "reviewer"
                self.logger.info(f"Report will be reviewed (revision {revision_count + 1}/{settings.max_iterations})")
            else:
                next_action = "publisher"
                self.logger.info("Report will be published (max revisions reached)")
            
            return {
                "draft": draft,
                "messages": [
                    HumanMessage(
                        content=f"Draft report completed ({len(draft)} characters)"
                    )
                ],
                "next_action": next_action,
            }
            
        except Exception as e:
            self.logger.error(f"Writing error: {e}", exc_info=True)
            print(f"Writing error: {e}")
            return {
                "messages": [HumanMessage(content=f"Writing error: {str(e)}")],
                "next_action": "end",
                "should_continue": False,
            }


# Global writer instance
writer_agent = WriterAgent()