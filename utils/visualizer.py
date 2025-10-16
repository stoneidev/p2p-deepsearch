"""Visualization utilities for reports and statistics."""

from typing import List, Dict, Any
from datetime import datetime


def create_ascii_bar_chart(
    data: Dict[str, int],
    title: str = "Chart",
    max_width: int = 50
) -> str:
    """Create ASCII bar chart.
    
    Args:
        data: Dictionary of label: value pairs
        title: Chart title
        max_width: Maximum width of bars
        
    Returns:
        ASCII art bar chart
    """
    if not data:
        return "No data to display"
    
    # Find max value for scaling
    max_value = max(data.values())
    
    lines = []
    lines.append("\n" + "=" * 60)
    lines.append(title)
    lines.append("=" * 60)
    
    for label, value in data.items():
        # Calculate bar width
        bar_width = int((value / max_value) * max_width) if max_value > 0 else 0
        bar = "█" * bar_width
        
        # Format line
        lines.append(f"{label:.<30} {bar} {value}")
    
    lines.append("=" * 60)
    
    return "\n".join(lines)


def create_progress_bar(
    current: int,
    total: int,
    prefix: str = "",
    suffix: str = "",
    length: int = 50,
    fill: str = "█"
) -> str:
    """Create a progress bar.
    
    Args:
        current: Current progress
        total: Total items
        prefix: Prefix string
        suffix: Suffix string
        length: Length of progress bar
        fill: Fill character
        
    Returns:
        Progress bar string
    """
    percent = current / total if total > 0 else 0
    filled_length = int(length * percent)
    bar = fill * filled_length + "-" * (length - filled_length)
    
    return f"\r{prefix} |{bar}| {percent:.1%} {suffix}"


def create_table(
    headers: List[str],
    rows: List[List[Any]],
    title: str = ""
) -> str:
    """Create ASCII table.
    
    Args:
        headers: Column headers
        rows: Data rows
        title: Table title
        
    Returns:
        ASCII art table
    """
    if not headers or not rows:
        return "No data to display"
    
    # Calculate column widths
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))
    
    # Create separator
    separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    
    lines = []
    
    # Title
    if title:
        total_width = sum(col_widths) + len(col_widths) * 3 + 1
        lines.append("=" * total_width)
        lines.append(title.center(total_width))
        lines.append("=" * total_width)
    
    # Header
    lines.append(separator)
    header_line = "|"
    for i, header in enumerate(headers):
        header_line += f" {str(header).ljust(col_widths[i])} |"
    lines.append(header_line)
    lines.append(separator)
    
    # Rows
    for row in rows:
        row_line = "|"
        for i, cell in enumerate(row):
            row_line += f" {str(cell).ljust(col_widths[i])} |"
        lines.append(row_line)
    
    lines.append(separator)
    
    return "\n".join(lines)


def create_summary_box(
    title: str,
    items: Dict[str, Any],
    width: int = 60
) -> str:
    """Create a summary box with key-value pairs.
    
    Args:
        title: Box title
        items: Dictionary of key-value pairs
        width: Box width
        
    Returns:
        ASCII art summary box
    """
    lines = []
    
    # Top border
    lines.append("╔" + "═" * (width - 2) + "╗")
    
    # Title
    title_line = f"║ {title.center(width - 4)} ║"
    lines.append(title_line)
    
    # Separator
    lines.append("╠" + "═" * (width - 2) + "╣")
    
    # Items
    for key, value in items.items():
        # Format key-value pair
        key_str = f"{key}:"
        value_str = str(value)
        
        # Calculate padding
        content_width = width - 4
        key_width = len(key_str)
        value_width = len(value_str)
        padding = content_width - key_width - value_width
        
        if padding >= 0:
            line = f"║ {key_str}{' ' * padding}{value_str} ║"
        else:
            # Truncate value if too long
            available = content_width - key_width - 3
            value_str = value_str[:available] + "..."
            line = f"║ {key_str} {value_str} ║"
        
        lines.append(line)
    
    # Bottom border
    lines.append("╚" + "═" * (width - 2) + "╝")
    
    return "\n".join(lines)


def create_timeline(events: List[Dict[str, str]]) -> str:
    """Create a timeline visualization.
    
    Args:
        events: List of event dictionaries with 'time' and 'event' keys
        
    Returns:
        ASCII art timeline
    """
    if not events:
        return "No events to display"
    
    lines = []
    lines.append("\n" + "=" * 60)
    lines.append("Timeline")
    lines.append("=" * 60)
    
    for i, event in enumerate(events):
        time_str = event.get("time", "")
        event_str = event.get("event", "")
        
        # Format time
        if isinstance(time_str, datetime):
            time_str = time_str.strftime("%H:%M:%S")
        
        # Add connector
        if i == 0:
            lines.append(f"┌─ {time_str} - {event_str}")
        elif i == len(events) - 1:
            lines.append(f"└─ {time_str} - {event_str}")
        else:
            lines.append(f"├─ {time_str} - {event_str}")
    
    lines.append("=" * 60)
    
    return "\n".join(lines)


def create_stats_dashboard(stats: Dict[str, Any]) -> str:
    """Create a statistics dashboard.
    
    Args:
        stats: Dictionary of statistics
        
    Returns:
        Formatted dashboard
    """
    lines = []
    
    lines.append("\n" + "┏" + "━" * 58 + "┓")
    lines.append("┃" + " " * 18 + "📊 STATISTICS DASHBOARD" + " " * 17 + "┃")
    lines.append("┣" + "━" * 58 + "┫")
    
    for key, value in stats.items():
        # Format value
        if isinstance(value, float):
            value_str = f"{value:.2f}"
        elif isinstance(value, int):
            value_str = f"{value:,}"
        else:
            value_str = str(value)
        
        # Create line
        line = f"┃ {key:.<40} {value_str:>15} ┃"
        lines.append(line)
    
    lines.append("┗" + "━" * 58 + "┛")
    
    return "\n".join(lines)


def print_research_header(task: str, industry: str):
    """Print a decorative research header.
    
    Args:
        task: Research task
        industry: Target industry
    """
    width = 70
    
    print("\n" + "╔" + "═" * (width - 2) + "╗")
    print("║" + "🔬 INDUSTRY RESEARCH MULTI-AGENT SYSTEM".center(width - 2) + "║")
    print("╠" + "═" * (width - 2) + "╣")
    print("║" + " " * (width - 2) + "║")
    print("║" + f"  Task: {task[:width-10]}".ljust(width - 2) + "║")
    print("║" + f"  Industry: {industry}".ljust(width - 2) + "║")
    print("║" + " " * (width - 2) + "║")
    print("║" + f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".ljust(width - 2) + "║")
    print("║" + " " * (width - 2) + "║")
    print("╚" + "═" * (width - 2) + "╝")


def print_research_footer(
    duration: float,
    sources: int,
    report_length: int
):
    """Print a decorative research footer with results.
    
    Args:
        duration: Research duration in seconds
        sources: Number of sources
        report_length: Report length in characters
    """
    width = 70
    
    print("\n" + "╔" + "═" * (width - 2) + "╗")
    print("║" + "✅ RESEARCH COMPLETED".center(width - 2) + "║")
    print("╠" + "═" * (width - 2) + "╣")
    print("║" + " " * (width - 2) + "║")
    print("║" + f"  Duration: {duration:.2f} seconds".ljust(width - 2) + "║")
    print("║" + f"  Sources Analyzed: {sources}".ljust(width - 2) + "║")
    print("║" + f"  Report Length: {report_length:,} characters".ljust(width - 2) + "║")
    print("║" + " " * (width - 2) + "║")
    print("╚" + "═" * (width - 2) + "╝")


# Usage example
if __name__ == "__main__":
    # Example: Bar chart
    data = {
        "Planning": 15,
        "Research": 90,
        "Writing": 45,
        "Review": 20,
        "Publishing": 10,
    }
    print(create_ascii_bar_chart(data, "Agent Execution Time (seconds)"))
    
    # Example: Table
    headers = ["Agent", "Duration (s)", "Status"]
    rows = [
        ["Planner", 15.2, "✓ Complete"],
        ["Researcher", 89.7, "✓ Complete"],
        ["Writer", 44.3, "✓ Complete"],
        ["Reviewer", 18.9, "✓ Complete"],
    ]
    print("\n" + create_table(headers, rows, "Execution Summary"))
    
    # Example: Summary box
    summary = {
        "Total Duration": "178.1s",
        "Sources Analyzed": 25,
        "Report Length": "4,532 words",
        "Quality Score": "9.2/10",
    }
    print("\n" + create_summary_box("Research Summary", summary))
    
    # Example: Dashboard
    stats = {
        "Total Searches": 12,
        "Search Results": 156,
        "Tokens Used": 47830,
        "API Cost": 0.87,
        "Cache Hits": 3,
    }
    print(create_stats_dashboard(stats))