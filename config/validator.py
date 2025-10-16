"""Configuration validation utilities."""

from typing import List, Tuple, Optional
from pathlib import Path
import re


class ConfigValidator:
    """Validator for configuration settings."""
    
    @staticmethod
    def validate_api_key(key: str, provider: str) -> Tuple[bool, Optional[str]]:
        """Validate API key format.
        
        Args:
            key: API key to validate
            provider: Provider name (anthropic, tavily)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not key:
            return False, f"{provider} API key is empty"
        
        if key == f"your_{provider}_api_key_here":
            return False, f"{provider} API key is not configured (using placeholder)"
        
        # Anthropic keys start with 'sk-ant-'
        if provider == "anthropic":
            if not key.startswith("sk-ant-"):
                return False, "Anthropic API key should start with 'sk-ant-'"
        
        # Tavily keys start with 'tvly-'
        if provider == "tavily":
            if not key.startswith("tvly-"):
                return False, "Tavily API key should start with 'tvly-'"
        
        return True, None
    
    @staticmethod
    def validate_model_name(model: str) -> Tuple[bool, Optional[str]]:
        """Validate Claude model name.
        
        Args:
            model: Model name
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        valid_models = [
            "claude-sonnet-4-5-20250929",
            "claude-sonnet-4-20250514",
            "claude-opus-4-1-20250514",
            "claude-opus-4-20250514",
        ]
        
        if model not in valid_models:
            return False, f"Unknown model: {model}. Valid models: {', '.join(valid_models)}"
        
        return True, None
    
    @staticmethod
    def validate_temperature(temp: float) -> Tuple[bool, Optional[str]]:
        """Validate temperature setting.
        
        Args:
            temp: Temperature value
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not 0 <= temp <= 1:
            return False, f"Temperature must be between 0 and 1, got {temp}"
        
        return True, None
    
    @staticmethod
    def validate_max_tokens(tokens: int) -> Tuple[bool, Optional[str]]:
        """Validate max tokens setting.
        
        Args:
            tokens: Max tokens value
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if tokens < 100:
            return False, f"Max tokens too low: {tokens} (minimum: 100)"
        
        if tokens > 200000:
            return False, f"Max tokens too high: {tokens} (maximum: 200000)"
        
        return True, None
    
    @staticmethod
    def validate_output_directory(path: str) -> Tuple[bool, Optional[str]]:
        """Validate output directory.
        
        Args:
            path: Directory path
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            output_dir = Path(path)
            
            # Try to create if doesn't exist
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Check if writable
            test_file = output_dir / ".write_test"
            try:
                test_file.touch()
                test_file.unlink()
            except Exception as e:
                return False, f"Output directory not writable: {e}"
            
            return True, None
            
        except Exception as e:
            return False, f"Invalid output directory: {e}"
    
    @staticmethod
    def validate_output_formats(formats: List[str]) -> Tuple[bool, Optional[str]]:
        """Validate output formats.
        
        Args:
            formats: List of format strings
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        valid_formats = ["markdown", "pdf", "docx"]
        
        for fmt in formats:
            if fmt not in valid_formats:
                return False, f"Unknown format: {fmt}. Valid formats: {', '.join(valid_formats)}"
        
        if not formats:
            return False, "At least one output format must be specified"
        
        return True, None
    
    @staticmethod
    def validate_research_depth(depth: str) -> Tuple[bool, Optional[str]]:
        """Validate research depth setting.
        
        Args:
            depth: Research depth value
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        valid_depths = ["shallow", "medium", "deep"]
        
        if depth not in valid_depths:
            return False, f"Invalid research depth: {depth}. Valid: {', '.join(valid_depths)}"
        
        return True, None
    
    @staticmethod
    def validate_all(settings) -> List[str]:
        """Validate all settings.
        
        Args:
            settings: Settings object
            
        Returns:
            List of error messages (empty if all valid)
        """
        errors = []
        
        # API Keys
        is_valid, error = ConfigValidator.validate_api_key(
            settings.anthropic_api_key, "anthropic"
        )
        if not is_valid:
            errors.append(f"❌ {error}")
        
        is_valid, error = ConfigValidator.validate_api_key(
            settings.tavily_api_key, "tavily"
        )
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Model
        is_valid, error = ConfigValidator.validate_model_name(settings.claude_model)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Temperature
        is_valid, error = ConfigValidator.validate_temperature(settings.temperature)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Max Tokens
        is_valid, error = ConfigValidator.validate_max_tokens(settings.max_tokens)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Output Directory
        is_valid, error = ConfigValidator.validate_output_directory(settings.output_dir)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Output Formats
        formats = settings.get_output_formats_list() if hasattr(settings, 'get_output_formats_list') else settings.output_formats
        is_valid, error = ConfigValidator.validate_output_formats(formats)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        # Research Depth
        is_valid, error = ConfigValidator.validate_research_depth(settings.research_depth)
        if not is_valid:
            errors.append(f"❌ {error}")
        
        return errors


def validate_configuration(settings) -> bool:
    """Validate configuration and print results.
    
    Args:
        settings: Settings object to validate
        
    Returns:
        True if all validations pass
    """
    print("\n" + "=" * 60)
    print("Configuration Validation")
    print("=" * 60)
    
    errors = ConfigValidator.validate_all(settings)
    
    if errors:
        print("\n⚠️  Configuration Issues Found:\n")
        for error in errors:
            print(f"   {error}")
        print("\n" + "=" * 60)
        return False
    else:
        print("\n✅ All configuration checks passed!")
        print("\nAPI Keys:")
        print(f"   • Anthropic: {'*' * 20}...{settings.anthropic_api_key[-8:]}")
        print(f"   • Tavily: {'*' * 20}...{settings.tavily_api_key[-8:]}")
        print("\nModel Configuration:")
        print(f"   • Model: {settings.claude_model}")
        print(f"   • Max Tokens: {settings.max_tokens}")
        print(f"   • Temperature: {settings.temperature}")
        print("\nResearch Configuration:")
        print(f"   • Max Search Results: {settings.max_search_results}")
        print(f"   • Max Iterations: {settings.max_iterations}")
        print(f"   • Research Depth: {settings.research_depth}")
        print("\nOutput Configuration:")
        print(f"   • Directory: {settings.output_dir}")
        formats = settings.get_output_formats_list() if hasattr(settings, 'get_output_formats_list') else settings.output_formats
        print(f"   • Formats: {', '.join(formats)}")
        print("\n" + "=" * 60)
        return True


def print_setup_instructions():
    """Print setup instructions for missing configuration."""
    print("\n" + "=" * 60)
    print("Setup Instructions")
    print("=" * 60)
    print("\n1. Get Anthropic API Key:")
    print("   • Visit: https://console.anthropic.com/")
    print("   • Sign up or log in")
    print("   • Go to API Keys section")
    print("   • Create new key")
    print("\n2. Get Tavily API Key:")
    print("   • Visit: https://app.tavily.com/")
    print("   • Sign up or log in")
    print("   • Copy your API key")
    print("\n3. Configure .env file:")
    print("   • Copy .env.example to .env")
    print("   • Edit .env and add your API keys:")
    print("     ANTHROPIC_API_KEY=sk-ant-your-key-here")
    print("     TAVILY_API_KEY=tvly-your-key-here")
    print("\n" + "=" * 60)


# Usage example
if __name__ == "__main__":
    from config import settings
    
    print("Running configuration validation...")
    
    is_valid = validate_configuration(settings)
    
    if not is_valid:
        print_setup_instructions()