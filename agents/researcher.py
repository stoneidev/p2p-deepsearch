"""Researcher agent for information gathering."""

from typing import Dict, Any, List
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
from tools.search import search_engine
from utils.logger import setup_logger


class ResearcherAgent:
    """Agent responsible for conducting research and gathering information."""
    
    def __init__(self):
        """Initialize the researcher agent."""
        self.llm = ChatAnthropic(
            model=settings.claude_model,
            api_key=settings.anthropic_api_key,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )
        self.logger = setup_logger(name="researcher_agent")
        
    async def conduct_research(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Conduct research based on the plan.
        
        Args:
            state: Current research state
            
        Returns:
            Updated state with research findings
        """
        try:
            # Get search queries from metadata
            search_queries = state.get("metadata", {}).get("search_queries", [])
            
            self.logger.info(f"Starting research with {len(search_queries)} search queries")
            
            if not search_queries:
                self.logger.error("No search queries found in state")
                return {
                    "messages": [HumanMessage(content="No search queries found")],
                    "next_action": "end",
                    "should_continue": False,
                }
            
            # Perform searches
            self.logger.info(f"Conducting {len(search_queries)} searches...")
            print(f"🔍 Conducting {len(search_queries)} searches...")
            search_results = await search_engine.search_multiple(search_queries)
            
            self.logger.info(f"Found {len(search_results)} search results")
            print(f"📊 Found {len(search_results)} results")
            
            # Analyze and organize findings
            self.logger.info("Analyzing search results and organizing findings")
            organized_data = await self._analyze_results(
                state["task"],
                state["industry"],
                state["outline"],
                search_results
            )
            
            # Extract sources
            sources = [
                {
                    "title": result["title"],
                    "url": result["url"],
                    "relevance": result["score"]
                }
                for result in search_results[:20]  # Top 20 sources
            ]
            
            self.logger.info(f"Extracted {len(sources)} sources for citation")
            
            return {
                "search_results": search_results,
                "research_data": organized_data,
                "sources": sources,
                "messages": [
                    HumanMessage(
                        content=f"Research completed. Analyzed {len(search_results)} sources."
                    )
                ],
                "next_action": "writer",
            }
            
        except Exception as e:
            self.logger.error(f"Research error: {e}", exc_info=True)
            print(f"Research error: {e}")
            return {
                "messages": [HumanMessage(content=f"Research error: {str(e)}")],
                "next_action": "end",
                "should_continue": False,
            }
    
    async def _analyze_results(
        self,
        task: str,
        industry: str,
        outline: Dict,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze search results and organize by topic.
        
        Args:
            task: Research task
            industry: Target industry
            outline: Research outline
            results: Search results
            
        Returns:
            Organized research data
        """
        # Prepare context from search results
        context = "\n\n".join([
            f"Source: {r['title']}\nURL: {r['url']}\n{r['content']}"
            for r in results[:30]  # Use top 30 results
        ])
        
        system_prompt = """You are an expert research analyst specializing in industry research.

Analyze the provided search results and organize the information according to the research outline.

For each section in the outline:
1. Extract relevant facts, statistics, and insights
2. Identify key trends and patterns
3. Note any contradictions or differing viewpoints
4. Cite specific sources for each claim

IMPORTANT: Return ONLY valid JSON. No markdown, no explanations, just pure JSON.
Ensure all strings are properly escaped and all arrays/objects are properly closed."""

        user_message = f"""Industry: {industry}
Task: {task}

Research Outline:
{outline}

Search Results:
{context[:15000]}  # Limit context size

Organize the findings according to the research outline. For each section, provide:
- Key findings (with source citations)
- Important statistics and data points
- Notable trends or patterns
- Expert opinions or analysis

Return ONLY a valid JSON object with this exact structure (no additional text):
{{
  "sections": [
    {{
      "title": "Section title",
      "findings": ["Finding 1 with source", "Finding 2"],
      "statistics": ["Statistic 1", "Statistic 2"],
      "trends": ["Trend 1", "Trend 2"],
      "insights": ["Insight 1", "Insight 2"]
    }}
  ],
  "key_takeaways": ["Takeaway 1", "Takeaway 2"]
}}

Keep each finding concise (under 200 characters). Limit to 3-5 items per array."""

        try:
            self.logger.info("Sending analysis request to Claude")
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_message),
            ]
            
            response = await self.llm.ainvoke(messages)
            self.logger.info("Received analysis response from Claude")
            
            import json
            import re
            
            # Extract JSON from response content
            content = response.content.strip()
            
            # Remove markdown code blocks if present
            content = re.sub(r'^```json?\s*', '', content, flags=re.IGNORECASE | re.MULTILINE)
            content = re.sub(r'\s*```\s*$', '', content, flags=re.MULTILINE)
            content = content.strip()
            
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                
                # Try multiple parsing strategies
                parsing_strategies = [
                    ("direct", lambda s: json.loads(s)),
                    ("fixed", lambda s: json.loads(self._fix_json_issues(s))),
                    ("truncated", lambda s: json.loads(self._truncate_incomplete_json(s))),
                ]
                
                organized_data = None
                for strategy_name, parse_func in parsing_strategies:
                    try:
                        organized_data = parse_func(json_str)
                        self.logger.info(f"Successfully parsed JSON using '{strategy_name}' strategy")
                        print(f"✅ JSON parsed successfully using '{strategy_name}' strategy")
                        break
                    except json.JSONDecodeError as err:
                        self.logger.debug(f"Strategy '{strategy_name}' failed: {err}")
                        continue
                
                # If all strategies failed, use fallback
                if organized_data is None:
                    self.logger.error("All JSON parsing strategies failed")
                    self.logger.error(f"Attempted to parse: {json_str[:500]}...")
                    print("❌ Could not parse JSON, using fallback")
                    organized_data = self._create_fallback_data(content)
            else:
                self.logger.warning(f"No JSON found in analysis response. Content: {content[:200]}...")
                print(f"⚠️  No JSON found in response, using fallback")
                organized_data = self._create_fallback_data(content)
            
            return organized_data
            
        except Exception as e:
            self.logger.error(f"Analysis error: {e}", exc_info=True)
            print(f"Analysis error: {e}")
            return {
                "sections": [],
                "key_takeaways": [],
                "error": str(e)
            }
    
    def _fix_json_issues(self, json_str: str) -> str:
        """Fix common JSON formatting issues.
        
        Args:
            json_str: Potentially malformed JSON string
            
        Returns:
            Fixed JSON string
        """
        import re
        
        # Remove markdown code blocks if present
        json_str = re.sub(r'^```json?\s*', '', json_str, flags=re.IGNORECASE)
        json_str = re.sub(r'\s*```$', '', json_str)
        
        # Escape unescaped quotes within strings (but not property quotes)
        # This is tricky, so we'll be conservative
        
        # Fix trailing commas before closing brackets/braces
        json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
        
        # Fix missing commas between array elements (conservative)
        # Pattern: ] followed by whitespace and [ or {
        json_str = re.sub(r']\s+([{\[])', r'],\1', json_str)
        
        # Fix missing commas between object properties (conservative)
        # Pattern: } followed by whitespace and "
        json_str = re.sub(r'}\s+(")', r'},\1', json_str)
        
        # Fix missing commas after closing brackets in arrays
        # Pattern: ] followed by "
        json_str = re.sub(r']\s+(")', r'],\1', json_str)
        
        # Try to truncate at the last complete object/array if JSON is incomplete
        if json_str.count('{') > json_str.count('}'):
            # Try to close unclosed braces
            missing_braces = json_str.count('{') - json_str.count('}')
            json_str += '}' * missing_braces
            
        if json_str.count('[') > json_str.count(']'):
            # Try to close unclosed brackets
            missing_brackets = json_str.count('[') - json_str.count(']')
            json_str += ']' * missing_brackets
        
        return json_str
    
    def _truncate_incomplete_json(self, json_str: str) -> str:
        """Truncate JSON at the last complete structure.
        
        Args:
            json_str: Potentially incomplete JSON string
            
        Returns:
            Truncated JSON string
        """
        import json
        
        # Try to find the last complete JSON object
        # Start from the end and work backwards
        for i in range(len(json_str), 0, -1):
            try:
                # Try parsing progressively smaller substrings
                test_str = json_str[:i]
                
                # Ensure balanced braces/brackets
                open_braces = test_str.count('{')
                close_braces = test_str.count('}')
                open_brackets = test_str.count('[')
                close_brackets = test_str.count(']')
                
                # Add missing closures
                if open_braces > close_braces:
                    test_str += '}' * (open_braces - close_braces)
                if open_brackets > close_brackets:
                    test_str += ']' * (open_brackets - close_brackets)
                
                # Try to parse
                json.loads(test_str)
                return test_str
            except (json.JSONDecodeError, ValueError):
                continue
        
        # If nothing works, return original
        return json_str
    
    def _create_fallback_data(self, content: str) -> Dict[str, Any]:
        """Create fallback structured data from plain text response.
        
        Args:
            content: Plain text response content
            
        Returns:
            Structured data dictionary
        """
        # Try to extract some meaningful content
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        return {
            "sections": [
                {
                    "title": "Research Findings",
                    "findings": lines[:10] if len(lines) > 0 else ["No structured data available"],
                    "statistics": [],
                    "trends": [],
                    "insights": []
                }
            ],
            "key_takeaways": lines[10:15] if len(lines) > 10 else [],
            "note": "Data extracted from unstructured response"
        }


# Global researcher instance
researcher_agent = ResearcherAgent()