"""Configuration presets for different use cases."""

from typing import Dict, Any
from dataclasses import dataclass


@dataclass
class ConfigPreset:
    """Configuration preset."""
    name: str
    description: str
    settings: Dict[str, Any]
    estimated_time: str
    estimated_cost: str


# Predefined configuration presets
PRESETS = {
    "economy": ConfigPreset(
        name="Economy",
        description="Fast and cost-effective research",
        settings={
            "max_search_results": 5,
            "research_depth": "shallow",
            "max_iterations": 1,
            "temperature": 0.5,
            "output_formats": ["markdown"],
        },
        estimated_time="2-3 minutes",
        estimated_cost="$0.30 per research"
    ),
    
    "balanced": ConfigPreset(
        name="Balanced",
        description="Good balance of quality and efficiency (default)",
        settings={
            "max_search_results": 10,
            "research_depth": "medium",
            "max_iterations": 2,
            "temperature": 0.7,
            "output_formats": ["markdown", "pdf"],
        },
        estimated_time="3-5 minutes",
        estimated_cost="$0.55 per research"
    ),
    
    "premium": ConfigPreset(
        name="Premium",
        description="Highest quality, comprehensive research",
        settings={
            "max_search_results": 20,
            "research_depth": "deep",
            "max_iterations": 3,
            "temperature": 0.7,
            "output_formats": ["markdown", "pdf", "docx"],
        },
        estimated_time="5-8 minutes",
        estimated_cost="$1.20 per research"
    ),
    
    "development": ConfigPreset(
        name="Development",
        description="Quick testing and development",
        settings={
            "max_search_results": 3,
            "research_depth": "shallow",
            "max_iterations": 1,
            "temperature": 0.7,
            "output_formats": ["markdown"],
            "cache_enabled": True,
        },
        estimated_time="1-2 minutes",
        estimated_cost="$0.20 per research"
    ),
    
    "enterprise": ConfigPreset(
        name="Enterprise",
        description="Maximum quality for business decisions",
        settings={
            "max_search_results": 25,
            "research_depth": "deep",
            "max_iterations": 4,
            "temperature": 0.6,
            "output_formats": ["markdown", "pdf", "docx"],
            "enable_monitoring": True,
        },
        estimated_time="8-12 minutes",
        estimated_cost="$1.50 per research"
    ),
}


def apply_preset(preset_name: str) -> Dict[str, Any]:
    """Apply a configuration preset.
    
    Args:
        preset_name: Name of the preset to apply
        
    Returns:
        Dictionary of settings to update
        
    Raises:
        ValueError: If preset name is not found
    """
    if preset_name not in PRESETS:
        available = ", ".join(PRESETS.keys())
        raise ValueError(f"Unknown preset: {preset_name}. Available: {available}")
    
    return PRESETS[preset_name].settings


def list_presets() -> None:
    """Print all available presets."""
    print("\n" + "=" * 70)
    print("Available Configuration Presets")
    print("=" * 70)
    
    for key, preset in PRESETS.items():
        print(f"\n📋 {preset.name} ({key})")
        print(f"   {preset.description}")
        print(f"   ⏱️  Time: {preset.estimated_time}")
        print(f"   💰 Cost: {preset.estimated_cost}")
        print(f"   Settings:")
        for setting, value in preset.settings.items():
            print(f"      • {setting}: {value}")
    
    print("\n" + "=" * 70)


def apply_preset_to_settings(preset_name: str) -> None:
    """Apply preset to global settings.
    
    Args:
        preset_name: Name of the preset to apply
    """
    from config import settings
    
    preset_settings = apply_preset(preset_name)
    
    for key, value in preset_settings.items():
        if hasattr(settings, key):
            setattr(settings, key, value)
    
    print(f"✓ Applied '{preset_name}' preset")


def get_preset_for_use_case(use_case: str) -> str:
    """Get recommended preset for a use case.
    
    Args:
        use_case: Description of the use case
        
    Returns:
        Recommended preset name
    """
    use_case_lower = use_case.lower()
    
    # Quick/Fast
    if any(word in use_case_lower for word in ["quick", "fast", "brief", "overview"]):
        return "economy"
    
    # Development/Testing
    if any(word in use_case_lower for word in ["test", "dev", "debug", "trial"]):
        return "development"
    
    # Enterprise/Critical
    if any(word in use_case_lower for word in ["enterprise", "critical", "executive", "board"]):
        return "enterprise"
    
    # Premium/Deep
    if any(word in use_case_lower for word in ["deep", "comprehensive", "detailed", "thorough"]):
        return "premium"
    
    # Default
    return "balanced"


# Usage examples
if __name__ == "__main__":
    print("Configuration Presets Demo")
    print()
    
    # List all presets
    list_presets()
    
    # Apply a preset
    print("\nApplying 'balanced' preset...")
    settings_dict = apply_preset("balanced")
    print(f"Settings: {settings_dict}")
    
    # Get recommendation
    print("\nGetting recommendation...")
    recommended = get_preset_for_use_case("I need a quick overview")
    print(f"Recommended preset: {recommended}")