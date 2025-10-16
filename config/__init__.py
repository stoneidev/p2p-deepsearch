"""Configuration package.

This package manages all configuration settings for the Industry Research
Multi-Agent System using Pydantic Settings.

Settings are loaded from:
1. Environment variables
2. .env file
3. Default values

Usage:
    from config import settings
    
    # Access settings
    print(settings.claude_model)
    print(settings.max_iterations)
    
    # Validate API keys
    if not settings.validate_api_keys():
        raise ValueError("API keys not configured")
    
    # Print configuration
    settings.print_summary()
    
Available Settings:
    API Keys:
        - anthropic_api_key: Anthropic Claude API key
        - tavily_api_key: Tavily Search API key
    
    Model Configuration:
        - claude_model: Claude model to use (default: claude-sonnet-4-5-20250929)
        - max_tokens: Maximum tokens per response (default: 8000)
        - temperature: Model temperature 0-1 (default: 0.7)
    
    Research Configuration:
        - max_search_results: Max results per search (default: 10)
        - max_iterations: Max revision cycles (default: 3)
        - research_depth: Search depth shallow/medium/deep (default: deep)
    
    Output Configuration:
        - output_dir: Directory for reports (default: ./output)
        - output_formats: List of formats (default: [markdown, pdf, docx])
    
    Cache Configuration:
        - cache_enabled: Enable search caching (default: True)
        - cache_ttl_hours: Cache time-to-live (default: 24)
    
    Performance Configuration:
        - enable_monitoring: Enable monitoring (default: True)
        - log_level: Logging level (default: INFO)
"""

from .settings import settings, Settings

__all__ = [
    "settings",
    "Settings",
]

__version__ = "1.0.0"