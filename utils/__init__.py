"""Utility functions and helpers.

This package contains utility functions for:
- Logging: Structured logging with colors and file output
- Helpers: Text processing, formatting, and general utilities
- Monitoring: Performance tracking and benchmarking

Usage:
    # Logging
    from utils.logger import logger, log_agent_action
    logger.info("Starting research...")
    log_agent_action(logger, "Planner", "Creating plan")
    
    # Helpers
    from utils.helpers import clean_text, format_duration
    cleaned = clean_text(raw_text)
    duration_str = format_duration(elapsed_seconds)
    
    # Monitoring
    from utils.monitor import performance_monitor, track_performance
    
    with performance_monitor.track_operation("search"):
        # ... perform operation ...
        pass
    
    @track_performance("research")
    async def do_research():
        # ... research code ...
        pass
"""

from .logger import (
    logger,
    setup_logger,
    log_agent_action,
    log_error,
    log_progress,
    log_performance,
    log_research_summary,
)

from .helpers import (
    clean_text,
    extract_citations,
    format_sources,
    truncate_text,
    estimate_tokens,
    format_duration,
    create_metadata,
    validate_url,
    deduplicate_sources,
    split_into_chunks,
    extract_key_phrases,
    format_number,
    calculate_readability_score,
    merge_dicts,
    safe_get,
)

from .monitor import (
    performance_monitor,
    track_performance,
    TimingContext,
    benchmark_operation,
    print_benchmark_results,
)

__all__ = [
    # Logger
    "logger",
    "setup_logger",
    "log_agent_action",
    "log_error",
    "log_progress",
    "log_performance",
    "log_research_summary",
    
    # Helpers
    "clean_text",
    "extract_citations",
    "format_sources",
    "truncate_text",
    "estimate_tokens",
    "format_duration",
    "create_metadata",
    "validate_url",
    "deduplicate_sources",
    "split_into_chunks",
    "extract_key_phrases",
    "format_number",
    "calculate_readability_score",
    "merge_dicts",
    "safe_get",
    
    # Monitor
    "performance_monitor",
    "track_performance",
    "TimingContext",
    "benchmark_operation",
    "print_benchmark_results",
]

__version__ = "1.0.0"