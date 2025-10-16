"""Main entry point for the Industry Research Multi-Agent System."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from graph.workflow import research_workflow
from config.settings import settings
from config.validator import validate_configuration, print_setup_instructions
from config.presets import list_presets, apply_preset_to_settings, get_preset_for_use_case
from utils.visualizer import print_research_header, print_research_footer
from utils.logger import setup_logger, log_research_summary
from utils.monitor import performance_monitor, track_performance
import time


async def main():
    """Main execution function."""
    
    # Setup logger
    logger = setup_logger(
        name="industry_research",
        log_level="INFO",
        console_output=True,
        file_output=True
    )
    
    logger.info("Starting Industry Research Multi-Agent System")
    
    # Example research tasks - customize these!
    examples = [
        {
            "task": "Analyze the current state and future trends of artificial intelligence in healthcare",
            "industry": "Healthcare AI",
        },
        {
            "task": "Evaluate the electric vehicle market landscape, key players, and growth opportunities",
            "industry": "Electric Vehicles",
        },
        {
            "task": "Research the fintech industry focusing on blockchain and digital payments",
            "industry": "Financial Technology",
        },
        {
            "task": "Analyze the renewable energy sector, covering solar, wind, and energy storage technologies",
            "industry": "Renewable Energy",
        },
        {
            "task": "Study the e-commerce industry evolution, focusing on omnichannel strategies and AI personalization",
            "industry": "E-commerce",
        },
    ]
    
    # Print header
    print("\n" + "="*70)
    print(" "*15 + "INDUSTRY RESEARCH MULTI-AGENT SYSTEM")
    print(" "*20 + "Powered by Claude AI + LangGraph")
    print("="*70 + "\n")
    
    # Validate configuration
    logger.info("Validating configuration...")
    print("🔍 Validating configuration...")
    if not validate_configuration(settings):
        logger.error("Configuration validation failed")
        print_setup_instructions()
        return
    
    logger.info("Configuration validated successfully")
    print("\n✅ Configuration validated successfully!")
    print(f"🤖 Model: {settings.claude_model}")
    print(f"📁 Output directory: {settings.output_dir}\n")
    
    # Preset selection
    print("=" * 70)
    print("Configuration Presets")
    print("=" * 70)
    print("Choose a preset for your research:")
    print("1. Economy - Fast and cost-effective (2-3 min, $0.30)")
    print("2. Balanced - Good balance of quality and efficiency (3-5 min, $0.55)")
    print("3. Premium - Highest quality, comprehensive (5-8 min, $1.20)")
    print("4. Development - Quick testing (1-2 min, $0.20)")
    print("5. Enterprise - Maximum quality for business (8-12 min, $1.50)")
    print("6. Show all presets")
    print("7. Use current settings")
    
    preset_choice = input("\nSelect preset (1-7) or press Enter for balanced: ").strip()
    
    preset_mapping = {
        "1": "economy",
        "2": "balanced", 
        "3": "premium",
        "4": "development",
        "5": "enterprise"
    }
    
    if preset_choice == "6":
        list_presets()
        return
    elif preset_choice in preset_mapping:
        preset_name = preset_mapping[preset_choice]
        apply_preset_to_settings(preset_name)
    elif preset_choice == "7":
        print("✓ Using current settings")
    else:
        # Default to balanced
        apply_preset_to_settings("balanced")
    
    print()
    
    # Show examples
    print("=" * 70)
    print("Example Research Tasks:")
    print("=" * 70)
    for i, example in enumerate(examples, 1):
        print(f"\n{i}. {example['task']}")
        print(f"   Industry: {example['industry']}")
    
    print("\n" + "-"*70 + "\n")
    
    # Get user input
    choice = input("Select an example (1-5) or press Enter for custom: ").strip()
    
    if choice and choice.isdigit() and 1 <= int(choice) <= len(examples):
        selected = examples[int(choice) - 1]
        task = selected["task"]
        industry = selected["industry"]
        logger.info(f"Selected example task: {task[:50]}...")
    else:
        task = input("\nEnter your research task: ").strip()
        if not task:
            logger.error("Task cannot be empty")
            print("❌ Task cannot be empty")
            return
        
        industry = input("Enter the target industry: ").strip()
        if not industry:
            logger.error("Industry cannot be empty")
            print("❌ Industry cannot be empty")
            return
        
        logger.info(f"Custom task: {task[:50]}...")
    
    logger.info(f"Starting research for industry: {industry}")
    
    # Print research header
    print_research_header(task, industry)
    
    print("\n⏱️  This may take 3-5 minutes depending on complexity...")
    print("="*70 + "\n")
    
    # Track time
    start_time = time.time()
    
    try:
        # Run the workflow with performance monitoring
        logger.info("Starting research workflow")
        with performance_monitor.track_operation("research_workflow"):
            final_state = await research_workflow.run(task, industry)
        
        # Calculate duration
        duration = time.time() - start_time
        logger.info(f"Research workflow completed in {duration:.2f} seconds")
        
        # Get cache statistics
        from tools.search import search_engine
        cache_stats = search_engine.get_cache_stats()
        
        # Log performance metrics
        performance_monitor.log_metrics(
            task=task,
            industry=industry,
            additional_metrics={
                "report_length": len(final_state.get("final_report", "")),
                "sources_count": len(final_state.get("sources", [])),
                "total_duration": duration,
                "cache_hits": cache_stats["hits"],
                "cache_misses": cache_stats["misses"],
                "cache_hit_rate": cache_stats["hit_rate"]
            }
        )
        
        # Display results
        print("\n" + "="*70)
        print("RESEARCH SUMMARY")
        print("="*70)
        
        if final_state.get("final_report"):
            report_length = len(final_state["final_report"])
            sources_count = len(final_state.get("sources", []))
            
            # Log research summary
            log_research_summary(
                logger, task, industry, sources_count, report_length, duration
            )
            
            print(f"\n📊 Report length: {report_length:,} characters")
            print(f"📚 Sources cited: {sources_count}")
            print(f"⏱️  Duration: {duration:.2f} seconds")
            
            # Display cache statistics
            if cache_stats["total"] > 0:
                print(f"🎯 Cache hits: {cache_stats['hits']}/{cache_stats['total']} ({cache_stats['hit_rate']}%)")
            else:
                print("🎯 Cache: No searches performed")
            
            published_files = final_state.get("metadata", {}).get("published_files", [])
            if published_files:
                print(f"\n📄 Published files:")
                for file_path in published_files:
                    print(f"   - {file_path}")
                logger.info(f"Published files: {published_files}")
            
            # Print footer
            print_research_footer(duration, sources_count, report_length)
            
            logger.info("Research completed successfully")
            print("\n✅ Research completed successfully!")
        else:
            logger.warning("Research completed but no final report generated")
            print("\n⚠️  Research completed but no final report generated")
            print("Check the console output for errors")
        
        print("\n" + "="*70 + "\n")
        
    except KeyboardInterrupt:
        logger.warning("Research interrupted by user")
        print("\n\n⚠️  Research interrupted by user")
    except Exception as e:
        logger.error(f"Error during research: {e}", exc_info=True)
        print(f"\n\n❌ Error during research: {e}")
        import traceback
        traceback.print_exc()


def run_cli():
    """CLI entry point."""
    asyncio.run(main())


if __name__ == "__main__":
    run_cli()