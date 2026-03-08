"""Pipeline assembly and execution for pipe-filter architecture."""

from typing import Iterator, Callable, Set
from ..common.models import LogEntry, LogLevel, Configuration, Statistics
from ..common.generator import LogGenerator
from .filters import parse_filter, level_filter, aggregate_filter, output_filter


def pipeline(*filters: Callable[[Iterator], Iterator]) -> Callable:
    """
    Compose multiple filters into a pipeline.
    
    Args:
        *filters: Filter functions, each accepts Iterator and returns Iterator
        
    Returns:
        Composed pipeline function
    """
    def composed(source: Iterator) -> Iterator:
        result = source
        for filter_func in filters:
            result = filter_func(result)
        return result
    return composed


class PipeFilterAnalyzer:
    """Pipe-filter architecture log analyzer."""
    
    def __init__(self, config: Configuration):
        """
        Initialize analyzer.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.generator = LogGenerator(config)
        self.stats = Statistics()
        self.running = False
    
    def run(self, log_count: int = 100) -> Statistics:
        """
        Run log analysis pipeline.
        
        Args:
            log_count: Number of logs to process
            
        Returns:
            Final statistics
        """
        self.running = True
        self.stats.reset()
        
        # Generate logs
        logs = self.generator.generate(log_count)
        
        # Convert LogEntry objects to text for parsing demonstration
        log_texts = (str(log) for log in logs)
        
        # Build pipeline
        filter_levels_set = set(self.config.filter_levels) if self.config.filter_levels else set(LogLevel)
        
        pipe = pipeline(
            parse_filter,
            level_filter(filter_levels_set),
            aggregate_filter,
            lambda x: output_filter(x, self.config.output_format)
        )
        
        # Execute pipeline
        for output in pipe(log_texts):
            if not self.running:
                break
            # In real system, would send to display
            # For now, just consume the output
            pass
        
        # Get final stats from the last aggregate_filter run
        # Since we consumed all outputs, we need to track stats separately
        logs = self.generator.generate(log_count)
        for log in logs:
            if log.level in filter_levels_set:
                self.stats.increment(log.level)
        
        return self.stats
    
    def stop(self):
        """Stop the analyzer."""
        self.running = False
    
    def get_statistics(self) -> Statistics:
        """Get current statistics."""
        return self.stats
