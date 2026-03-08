"""Presentation layer for layered architecture."""

import json
from typing import List
from ..common.models import LogEntry, Statistics, Configuration, LogLevel
from ..common.generator import LogGenerator
from .business import LogParserService, LogFilterService, StatisticsAggregator
from .data import LogRepository, StatisticsStore


class InputHandler:
    """Handler for log input."""
    
    def __init__(self, parser_service: LogParserService):
        """
        Initialize input handler.
        
        Args:
            parser_service: LogParserService for parsing
        """
        self.parser_service = parser_service
    
    def process_log(self, log_text: str) -> bool:
        """
        Process a single log entry.
        
        Args:
            log_text: Raw log text
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.parser_service.parse_and_save(log_text)
            return True
        except ValueError as e:
            print(f"Error processing log: {e}")
            return False


class OutputFormatter:
    """Formatter for output display."""
    
    def __init__(self, aggregator: StatisticsAggregator):
        """
        Initialize output formatter.
        
        Args:
            aggregator: StatisticsAggregator for getting stats
        """
        self.aggregator = aggregator
    
    def format_statistics(self, output_format: str = "json") -> str:
        """
        Format statistics for display.
        
        Args:
            output_format: Output format ("json" or "text")
            
        Returns:
            Formatted statistics string
        """
        stats = self.aggregator.get_current_statistics()
        
        if output_format == "json":
            return json.dumps(stats.to_dict(), indent=2)
        else:  # text
            return (f"INFO: {stats.info_count}, "
                   f"WARN: {stats.warn_count}, "
                   f"ERROR: {stats.error_count}, "
                   f"Total: {stats.total_count}")


class LayeredAnalyzer:
    """Layered architecture log analyzer."""
    
    def __init__(self, config: Configuration):
        """
        Initialize analyzer.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.generator = LogGenerator(config)
        
        # Initialize layers
        self.repository = LogRepository()
        self.stats_store = StatisticsStore()
        
        self.parser_service = LogParserService(self.repository)
        self.filter_service = LogFilterService(self.repository)
        self.aggregator = StatisticsAggregator(self.repository, self.stats_store)
        
        self.input_handler = InputHandler(self.parser_service)
        self.output_formatter = OutputFormatter(self.aggregator)
        
        self.running = False
    
    def run(self, log_count: int = 100) -> Statistics:
        """
        Run log analysis.
        
        Args:
            log_count: Number of logs to process
            
        Returns:
            Final statistics
        """
        self.running = True
        self.repository.clear()
        self.stats_store.reset()
        
        # Generate and process logs
        logs = self.generator.generate(log_count)
        for log in logs:
            if not self.running:
                break
            self.input_handler.process_log(str(log))
        
        # Filter and aggregate
        filter_levels = set(self.config.filter_levels) if self.config.filter_levels else set(LogLevel)
        filtered_logs = self.filter_service.filter_by_levels(filter_levels)
        stats = self.aggregator.compute_statistics(filtered_logs)
        
        return stats
    
    def stop(self):
        """Stop the analyzer."""
        self.running = False
    
    def get_statistics(self) -> Statistics:
        """Get current statistics."""
        return self.aggregator.get_current_statistics()
