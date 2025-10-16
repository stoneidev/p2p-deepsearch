"""Configuration settings for the Industry Research Agent."""

import os
from typing import Literal, List
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    anthropic_api_key: str = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    tavily_api_key: str = Field(default_factory=lambda: os.getenv("TAVILY_API_KEY", ""))
    
    # Model Configuration
    claude_model: str = Field(default="claude-sonnet-4-5-20250929")
    max_tokens: int = Field(default=8000)
    temperature: float = Field(default=0.7)
    
    # Research Configuration
    max_search_results: int = Field(default=10)
    max_iterations: int = Field(default=3)
    research_depth: Literal["shallow", "medium", "deep"] = Field(default="deep")
    
    # Output Configuration
    output_dir: str = Field(default="./output")
    output_formats: str = Field(default="markdown,pdf,docx")
    
    # Cache Configuration
    cache_enabled: bool = Field(default=True)
    cache_ttl_hours: int = Field(default=24)
    cache_dir: str = Field(default=".cache")
    
    # Performance Configuration
    enable_monitoring: bool = Field(default=True)
    log_level: str = Field(default="INFO")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        env_parse_none_str = "None"
        env_ignore_empty = True
    
    def validate_api_keys(self) -> bool:
        """Validate that required API keys are set.
        
        Returns:
            True if all required keys are set
        """
        if not self.anthropic_api_key or self.anthropic_api_key == "your_anthropic_api_key_here":
            return False
        
        if not self.tavily_api_key or self.tavily_api_key == "your_tavily_api_key_here":
            return False
        
        return True
    
    def get_output_formats_list(self) -> List[str]:
        """Get list of output formats.
        
        Returns:
            List of format strings
        """
        return [f.strip() for f in self.output_formats.split(",")]
    
    def print_summary(self) -> None:
        """Print configuration summary."""
        print("=" * 60)
        print("Configuration Summary")
        print("=" * 60)
        print(f"Claude Model: {self.claude_model}")
        print(f"Max Tokens: {self.max_tokens}")
        print(f"Temperature: {self.temperature}")
        print(f"Max Search Results: {self.max_search_results}")
        print(f"Max Iterations: {self.max_iterations}")
        print(f"Research Depth: {self.research_depth}")
        print(f"Output Directory: {self.output_dir}")
        print(f"Output Formats: {', '.join(self.get_output_formats_list())}")
        print(f"Cache Enabled: {self.cache_enabled}")
        print(f"Monitoring Enabled: {self.enable_monitoring}")
        print("=" * 60)


# Global settings instance
settings = Settings()