"""Reviewer agent for quality assurance."""

from typing import Dict, Any, List
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
import json


class ReviewerAgent:
    """Agent responsible for reviewing and providing feedback on reports."""
    
    def __init__(self):
        """Initialize the reviewer agent."""
        self.llm = ChatAnthropic(
            model=settings.claude_model,
            api_key=settings.anthropic_api_key,
            max_tokens=settings.max_tokens,
            temperature=0.3,  # Lower temperature for objective review
        )
        
    async def review_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Review the report and provide feedback.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with review feedback
        """
        try:
            draft = state.get("draft", "")
            
            if not draft:
                return {
                    "messages": [HumanMessage(content="No draft to review")],
                    "next_action": "end",
                    "should_continue": False,
                }
            
            system_prompt = """You are an expert research quality reviewer and editor.

Review the research report against these criteria:

1. **Completeness**: Does it cover all required sections?
2. **Accuracy**: Are facts and statistics properly cited?
3. **Depth**: Is the analysis sufficiently detailed and insightful?
4. **Clarity**: Is the writing clear and well-organized?
5. **Citations**: Are sources properly cited throughout?
6. **Objectivity**: Is the analysis balanced and unbiased?
7. **Actionability**: Does it provide useful insights and implications?

Provide specific, actionable feedback in JSON format:
{
  "overall_quality": 1-10,
  "is_satisfactory": true/false,
  "strengths": ["Strength 1", "Strength 2", ...],
  "issues": [
    {
      "category": "Category",
      "severity": "low/medium/high",
      "description": "Issue description",
      "suggestion": "How to fix"
    }
  ],
  "required_improvements": ["Improvement 1", "Improvement 2", ...],
  "optional_enhancements": ["Enhancement 1", "Enhancement 2", ...]
}"""

            user_message = f"""Review this industry research report:

TASK: {state['task']}
INDUSTRY: {state['industry']}

REPORT DRAFT:
{draft}

Provide detailed feedback on quality, completeness, and areas for improvement."""

            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]
            
            print("👀 Reviewing report...")
            response = await self.llm.ainvoke(messages)
            
            # Parse review
            import re
            
            # Extract JSON from response content
            content = response.content.strip()
            
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                try:
                    review = json.loads(json_str)
                except json.JSONDecodeError as json_err:
                    print(f"JSON parsing error: {json_err}")
                    print(f"Attempted to parse: {json_str[:200]}...")
                    review = {
                        "overall_quality": 5,
                        "is_satisfactory": False,
                        "strengths": [],
                        "issues": [{"category": "Parsing", "severity": "high", "description": "JSON parsing failed", "suggestion": "Check response format"}],
                        "required_improvements": ["Fix JSON parsing"],
                        "optional_enhancements": []
                    }
            else:
                print(f"Warning: No JSON found in response. Content: {content[:200]}...")
                review = {
                    "overall_quality": 5,
                    "is_satisfactory": False,
                    "strengths": [],
                    "issues": [{"category": "Format", "severity": "high", "description": "No JSON found in response", "suggestion": "Check response format"}],
                    "required_improvements": ["Provide proper JSON response"],
                    "optional_enhancements": []
                }
            
            is_satisfactory = review.get("is_satisfactory", False)
            issues = review.get("issues", [])
            required_improvements = review.get("required_improvements", [])
            
            # Prepare feedback for revision
            feedback = []
            for issue in issues:
                if issue.get("severity") in ["medium", "high"]:
                    feedback.append(f"[{issue['category']}] {issue['description']} - {issue['suggestion']}")
            
            feedback.extend(required_improvements)
            
            revision_count = state.get("revision_count", 0)
            
            # Determine next action
            if is_satisfactory or revision_count >= settings.max_iterations - 1:
                next_action = "publisher"
                print(f"✅ Report approved (Quality: {review.get('overall_quality', 0)}/10)")
            else:
                next_action = "revisor"
                print(f"🔄 Revision needed (Quality: {review.get('overall_quality', 0)}/10)")
            
            return {
                "review_feedback": feedback,
                "messages": [
                    HumanMessage(
                        content=f"Review complete. Quality: {review.get('overall_quality', 0)}/10"
                    )
                ],
                "next_action": next_action,
                "metadata": {
                    **state.get("metadata", {}),
                    "review": review,
                }
            }
            
        except Exception as e:
            print(f"Review error: {e}")
            # If review fails, proceed to publishing
            return {
                "messages": [HumanMessage(content=f"Review error: {str(e)}")],
                "next_action": "publisher",
            }


# Global reviewer instance
reviewer_agent = ReviewerAgent()