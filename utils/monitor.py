"""Performance monitoring utilities."""

import time
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from contextlib import contextmanager


class PerformanceMonitor:
    """Monitor and track performance metrics."""
    
    def __init__(self, log_file: str = "logs/performance.json"):
        """Initialize monitor.
        
        Args:
            log_file: Path to performance log file
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(exist_ok=True)
        self.current_metrics: Dict[str, Any] = {}
    
    @contextmanager
    def track_operation(self, operation_name: str):
        """Context manager to track operation time.
        
        Args:
            operation_name: Name of the operation
            
        Yields:
            None
        """
        start_time = time.time()
        start_memory = self._get_memory_usage()
        
        try:
            yield
        finally:
            end_time = time.time()
            end_memory = self._get_memory_usage()
            
            duration = end_time - start_time
            memory_delta = end_memory - start_memory if end_memory and start_memory else None
            
            self.current_metrics[operation_name] = {
                "duration_seconds": round(duration, 2),
                "memory_delta_mb": round(memory_delta, 2) if memory_delta else None,
                "timestamp": datetime.now().isoformat(),
            }
    
    def log_metrics(
        self,
        task: str,
        industry: str,
        additional_metrics: Optional[Dict[str, Any]] = None
    ):
        """Log performance metrics to file.
        
        Args:
            task: Research task
            industry: Target industry
            additional_metrics: Additional metrics to log
        """
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "industry": industry,
            "operations": self.current_metrics,
        }
        
        if additional_metrics:
            metrics.update(additional_metrics)
        
        # Append to log file
        try:
            with open(self.log_file, 'a') as f:
                json.dump(metrics, f)
                f.write('\n')
        except Exception as e:
            print(f"Error logging metrics: {e}")
        
        # Reset current metrics
        self.current_metrics = {}
    
    def get_summary(self, last_n: int = 10) -> Dict[str, Any]:
        """Get performance summary.
        
        Args:
            last_n: Number of recent entries to analyze
            
        Returns:
            Performance summary
        """
        if not self.log_file.exists():
            return {"error": "No performance data available"}
        
        try:
            # Read last N entries
            entries = []
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                for line in lines[-last_n:]:
                    entries.append(json.loads(line))
            
            if not entries:
                return {"error": "No performance data"}
            
            # Calculate averages
            operation_stats = {}
            
            for entry in entries:
                for op_name, op_data in entry.get("operations", {}).items():
                    if op_name not in operation_stats:
                        operation_stats[op_name] = {
                            "durations": [],
                            "memory_deltas": [],
                        }
                    
                    operation_stats[op_name]["durations"].append(
                        op_data["duration_seconds"]
                    )
                    
                    if op_data.get("memory_delta_mb"):
                        operation_stats[op_name]["memory_deltas"].append(
                            op_data["memory_delta_mb"]
                        )
            
            # Calculate summary
            summary = {
                "total_runs": len(entries),
                "operations": {}
            }
            
            for op_name, stats in operation_stats.items():
                durations = stats["durations"]
                memory_deltas = stats["memory_deltas"]
                
                summary["operations"][op_name] = {
                    "avg_duration_seconds": round(sum(durations) / len(durations), 2),
                    "min_duration_seconds": round(min(durations), 2),
                    "max_duration_seconds": round(max(durations), 2),
                }
                
                if memory_deltas:
                    summary["operations"][op_name]["avg_memory_delta_mb"] = round(
                        sum(memory_deltas) / len(memory_deltas), 2
                    )
            
            return summary
            
        except Exception as e:
            return {"error": f"Error generating summary: {str(e)}"}
    
    def print_summary(self, last_n: int = 10):
        """Print performance summary.
        
        Args:
            last_n: Number of recent entries to analyze
        """
        summary = self.get_summary(last_n)
        
        if "error" in summary:
            print(f"Error: {summary['error']}")
            return
        
        print("\n" + "=" * 60)
        print(f"Performance Summary (last {last_n} runs)")
        print("=" * 60)
        print(f"Total Runs: {summary['total_runs']}")
        print()
        
        for op_name, stats in summary["operations"].items():
            print(f"{op_name}:")
            print(f"  • Average: {stats['avg_duration_seconds']}s")
            print(f"  • Min: {stats['min_duration_seconds']}s")
            print(f"  • Max: {stats['max_duration_seconds']}s")
            if "avg_memory_delta_mb" in stats:
                print(f"  • Avg Memory: {stats['avg_memory_delta_mb']}MB")
            print()
        
        print("=" * 60)
    
    def _get_memory_usage(self) -> Optional[float]:
        """Get current memory usage in MB.
        
        Returns:
            Memory usage in MB or None if unavailable
        """
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            return None


# Global monitor instance
performance_monitor = PerformanceMonitor()


# Decorator for easy tracking
def track_performance(operation_name: str):
    """Decorator to track function performance.
    
    Args:
        operation_name: Name of the operation
        
    Returns:
        Decorated function
    """
    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            with performance_monitor.track_operation(operation_name):
                return await func(*args, **kwargs)
        
        def sync_wrapper(*args, **kwargs):
            with performance_monitor.track_operation(operation_name):
                return func(*args, **kwargs)
        
        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class TimingContext:
    """Context manager for timing operations."""
    
    def __init__(self, name: str, print_result: bool = True):
        """Initialize timing context.
        
        Args:
            name: Operation name
            print_result: Whether to print the result
        """
        self.name = name
        self.print_result = print_result
        self.start_time = None
        self.duration = None
    
    def __enter__(self):
        """Start timing."""
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End timing and optionally print."""
        self.duration = time.time() - self.start_time
        if self.print_result:
            print(f"⏱️  {self.name}: {self.duration:.2f}s")


def benchmark_operation(func, *args, iterations: int = 10, **kwargs):
    """Benchmark a function by running it multiple times.
    
    Args:
        func: Function to benchmark
        *args: Positional arguments for function
        iterations: Number of iterations
        **kwargs: Keyword arguments for function
        
    Returns:
        Dictionary with benchmark results
    """
    import asyncio
    
    durations = []
    
    for i in range(iterations):
        start = time.time()
        
        if asyncio.iscoroutinefunction(func):
            asyncio.run(func(*args, **kwargs))
        else:
            func(*args, **kwargs)
        
        duration = time.time() - start
        durations.append(duration)
    
    return {
        "iterations": iterations,
        "avg_duration": sum(durations) / len(durations),
        "min_duration": min(durations),
        "max_duration": max(durations),
        "total_duration": sum(durations),
    }


def print_benchmark_results(results: Dict[str, Any], operation_name: str = "Operation"):
    """Print benchmark results.
    
    Args:
        results: Benchmark results dictionary
        operation_name: Name of the operation
    """
    print("\n" + "=" * 60)
    print(f"Benchmark Results: {operation_name}")
    print("=" * 60)
    print(f"Iterations: {results['iterations']}")
    print(f"Average: {results['avg_duration']:.4f}s")
    print(f"Min: {results['min_duration']:.4f}s")
    print(f"Max: {results['max_duration']:.4f}s")
    print(f"Total: {results['total_duration']:.2f}s")
    print("=" * 60)