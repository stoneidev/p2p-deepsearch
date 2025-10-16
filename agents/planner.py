"""Planner agent for research planning."""

from typing import Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
from utils.logger import setup_logger


class PlannerAgent:
    """Agent responsible for planning the research approach."""
    
    def __init__(self):
        """Initialize the planner agent."""
        self.llm = ChatAnthropic(
            model=settings.claude_model,
            api_key=settings.anthropic_api_key,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )
        self.logger = setup_logger(name="planner_agent")
        
    async def plan_research(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Create a research plan based on the task and industry.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with research plan
        """
        self.logger.info(f"Planning research for industry: {state.get('industry', 'Unknown')}")
        self.logger.info(f"Research task: {state.get('task', 'Unknown')[:100]}...")
        system_prompt = """You are an expert research planner specializing in industry analysis.
        
Your task is to create a comprehensive research plan for industry analysis that covers:

1. **Market Overview**: Current market size, growth trends, key players
2. **Industry Structure**: Value chain, competitive dynamics, barriers to entry
3. **Technology & Innovation**: Emerging technologies, R&D trends, digital transformation
4. **Regulatory Environment**: Key regulations, policy changes, compliance requirements
5. **Consumer Trends**: Changing consumer behavior, preferences, demographics
6. **Business Model Analysis**: Revenue models, cost structures, profitability drivers
7. **Strategic Challenges**: Major pain points, threats, opportunities
8. **Future Outlook**: Growth projections, emerging opportunities, risk factors

For each section, generate:
- 3-5 specific research questions
- Key metrics to investigate
- Important data sources to consider

Format your response as a structured JSON with the following schema:
{
  "sections": [
    {
      "title": "Section Title",
      "description": "What to research",
      "questions": ["Question 1", "Question 2", ...],
      "metrics": ["Metric 1", "Metric 2", ...],
      "data_sources": ["Source 1", "Source 2", ...]
    }
  ],
  "priority_topics": ["Most important topic 1", "Topic 2", ...],
  "search_queries": ["Search query 1", "Query 2", ...]
}"""

        user_message = f"""Create a detailed research plan for the following:

Industry: {state['industry']}
Research Task: {state['task']}

Consider the specific characteristics of this industry and tailor the research plan accordingly.
Generate 10-15 targeted search queries that will help gather comprehensive information."""

        try:
            self.logger.info("Sending request to Claude for research planning")
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]
            
            response = await self.llm.ainvoke(messages)
            self.logger.info("Received response from Claude")
            
            # Parse the response
            import json
            import re
            
            # Extract JSON from response content
            content = response.content.strip()
            
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                try:
                    plan = json.loads(json_str)
                    self.logger.info("Successfully parsed JSON response")
                except json.JSONDecodeError as json_err:
                    self.logger.error(f"JSON parsing error: {json_err}")
                    self.logger.error(f"Attempted to parse: {json_str[:200]}...")
                    print(f"JSON parsing error: {json_err}")
                    print(f"Attempted to parse: {json_str[:200]}...")
                    
                    # Try to fix common JSON issues
                    fixed_json = self._fix_json_issues(json_str)
                    try:
                        plan = json.loads(fixed_json)
                        self.logger.info("Successfully fixed and parsed JSON")
                        print("✅ JSON fixed and parsed successfully")
                    except json.JSONDecodeError as fix_err:
                        self.logger.error(f"Could not fix JSON: {fix_err}")
                        print("❌ Could not fix JSON, using fallback")
                        # Create fallback plan
                        plan = {
                            "sections": [
                                {
                                    "title": "Market Overview",
                                    "description": "Current market size, growth trends, key players",
                                    "questions": ["What is the current market size?", "Who are the key players?"],
                                    "metrics": ["Market size", "Growth rate"],
                                    "data_sources": ["Industry reports", "Market research"]
                                }
                            ],
                            "priority_topics": [state['industry']],
                            "search_queries": [f"{state['industry']} market analysis", f"{state['industry']} industry trends"]
                        }
            else:
                # If no JSON found, create a fallback plan
                self.logger.warning(f"No JSON found in response. Content: {content[:200]}...")
                print(f"Warning: No JSON found in response. Content: {content[:200]}...")
                plan = {
                    "sections": [
                        {
                            "title": "Market Overview",
                            "description": "Current market size, growth trends, key players",
                            "questions": ["What is the current market size?", "Who are the key players?"],
                            "metrics": ["Market size", "Growth rate"],
                            "data_sources": ["Industry reports", "Market research"]
                        }
                    ],
                    "priority_topics": [state['industry']],
                    "search_queries": [f"{state['industry']} market analysis", f"{state['industry']} industry trends"]
                }
            
            # Extract search queries and subtopics
            search_queries = plan.get("search_queries", [])
            priority_topics = plan.get("priority_topics", [])
            
            self.logger.info(f"Created research plan with {len(search_queries)} search queries")
            self.logger.info(f"Priority topics: {priority_topics}")
            
            return {
                "outline": plan,
                "subtopics": priority_topics,
                "messages": [
                    HumanMessage(content=f"Research plan created with {len(search_queries)} search queries")
                ],
                "next_action": "researcher",
                "metadata": {
                    "search_queries": search_queries,
                }
            }
            
        except Exception as e:
            self.logger.error(f"Planning error: {e}", exc_info=True)
            print(f"Planning error: {e}")
            return {
                "messages": [HumanMessage(content=f"Planning error: {str(e)}")],
                "next_action": "end",
                "should_continue": False,
            }
    
    def _fix_json_issues(self, json_str: str) -> str:
        """Fix common JSON formatting issues.
        
        Args:
            json_str: Potentially malformed JSON string
            
        Returns:
            Fixed JSON string
        """
        import re
        
        # Fix missing commas between array elements
        # Look for patterns like "value" "next_value" and add comma
        json_str = re.sub(r'"\s*\n\s*"', '",\n"', json_str)
        
        # Fix missing commas between object properties
        # Look for patterns like "key": "value" "next_key" and add comma
        json_str = re.sub(r'"\s*\n\s*"([^"]+)":', '",\n"\1":', json_str)
        
        # Fix missing commas between array elements in objects
        # Look for patterns like "key": [value1 value2] and add commas
        json_str = re.sub(r'"([^"]+)"\s+"([^"]+)"', r'"\1", "\2"', json_str)
        
        # Fix trailing commas before closing brackets/braces
        json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
        
        # Fix missing quotes around keys
        json_str = re.sub(r'(\w+):', r'"\1":', json_str)
        
        return json_str


# Global planner instance
planner_agent = PlannerAgent()