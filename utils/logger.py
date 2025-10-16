"""Logging utilities."""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        """Format log record with colors."""
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logger(
    name: str = "industry_research",
    log_dir: str = "logs",
    log_level: str = "INFO",
    console_output: bool = True,
    file_output: bool = True,
) -> logging.Logger:
    """Setup and configure logger.
    
    Args:
        name: Logger name
        log_dir: Directory for log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        console_output: Enable console output
        file_output: Enable file output
        
    Returns:
        Configured logger instance
    """
    # Create logs directory
    logs_path = Path(log_dir)
    logs_path.mkdir(exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler with colors
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = ColoredFormatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if file_output:
        log_file = logs_path / f"research_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


def log_agent_action(
    logger: logging.Logger,
    agent_name: str,
    action: str,
    details: str = ""
):
    """Log agent action.
    
    Args:
        logger: Logger instance
        agent_name: Name of the agent
        action: Action being performed
        details: Additional details
    """
    message = f"[{agent_name}] {action}"
    if details:
        message += f" - {details}"
    logger.info(message)


def log_error(
    logger: logging.Logger,
    error: Exception,
    context: str = ""
):
    """Log error with context.
    
    Args:
        logger: Logger instance
        error: Exception that occurred
        context: Context information
    """
    message = f"Error: {str(error)}"
    if context:
        message = f"{context} - {message}"
    logger.error(message, exc_info=True)


def log_progress(
    logger: logging.Logger,
    current: int,
    total: int,
    message: str = "Progress"
):
    """Log progress information.
    
    Args:
        logger: Logger instance
        current: Current progress
        total: Total items
        message: Progress message
    """
    percentage = (current / total * 100) if total > 0 else 0
    logger.info(f"{message}: {current}/{total} ({percentage:.1f}%)")


def log_performance(
    logger: logging.Logger,
    operation: str,
    duration: float,
    details: Optional[dict] = None
):
    """Log performance metrics.
    
    Args:
        logger: Logger instance
        operation: Operation name
        duration: Duration in seconds
        details: Additional metrics
    """
    message = f"Performance [{operation}]: {duration:.2f}s"
    if details:
        detail_str = ", ".join(f"{k}={v}" for k, v in details.items())
        message += f" ({detail_str})"
    logger.info(message)


def log_research_summary(
    logger: logging.Logger,
    task: str,
    industry: str,
    sources_count: int,
    report_length: int,
    duration: float
):
    """Log research summary.
    
    Args:
        logger: Logger instance
        task: Research task
        industry: Target industry
        sources_count: Number of sources
        report_length: Report length in characters
        duration: Total duration in seconds
    """
    logger.info("=" * 60)
    logger.info("Research Summary")
    logger.info("=" * 60)
    logger.info(f"Task: {task}")
    logger.info(f"Industry: {industry}")
    logger.info(f"Sources: {sources_count}")
    logger.info(f"Report Length: {report_length:,} characters")
    logger.info(f"Duration: {duration:.2f} seconds")
    logger.info("=" * 60)


# Global logger instance
logger = setup_logger()


# Convenience functions using global logger
def debug(message: str):
    """Log debug message."""
    logger.debug(message)


def info(message: str):
    """Log info message."""
    logger.info(message)


def warning(message: str):
    """Log warning message."""
    logger.warning(message)


def error(message: str):
    """Log error message."""
    logger.error(message)


def critical(message: str):
    """Log critical message."""
    logger.critical(message)