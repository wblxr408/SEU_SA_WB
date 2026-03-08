"""Business logic layer for layered architecture."""

from typing import List, Set
from ..common.models import LogEntry, LogLevel, Statistics
from ..common.parser import LogParser
from ..common.error_handler import get_error_handler
from .data import LogRepository, StatisticsStore


class LogParserService:
    """Service for parsing logs."""
    
    def __init__(self, repository: LogRepository):
        """
        Initialize parser service.
        
        Args:
            repository: LogRepository for data access
        """
        self.repository = repository
    
    def parse_and_save(self, log_text: str) -> LogEntry:
        """
        Parse log text and save to repository.
        
        Args:
            log_text: Raw log text
            
        Returns:
            Parsed LogEntry (or None if parsing fails)
            
        Raises:
            ValueError: If parsing fails
        """
        error_handler = get_error_handler()
        error_handler.increment_processed()
        
        try:
            log = LogParser.parse(log_text)
            self.repository.save(log)
            return log
        except ValueError as e:
            error_handler.handle_parse_error(log_text, e)
            raise
        except Exception as e:
            error_handler.handle_component_error(e, 'LogParserService', log_text)
            raise


class LogFilterService:
    """Service for filtering logs."""
    
    def __init__(self, repository: LogRepository):
        """
        Initialize filter service.
        
        Args:
            repository: LogRepository for data access
        """
        self.repository = repository
    
    def filter_by_levels(self, levels: Set[LogLevel]) -> List[LogEntry]:
        """
        Filter logs by levels.
        
        Args:
            levels: Set of log levels to include
            
        Returns:
            Filtered list of LogEntry objects
        """
        all_logs = self.repository.get_all()
        return [log for log in all_logs if log.level in levels]


class StatisticsAggregator:
    """Service for aggregating statistics."""
    
    def __init__(self, repository: LogRepository, stats_store: StatisticsStore):
        """
        Initialize aggregator.
        
        Args:
            repository: LogRepository for data access
            stats_store: StatisticsStore for storing results
        """
        self.repository = repository
        self.stats_store = stats_store
    
    def compute_statistics(self, logs: List[LogEntry]) -> Statistics:
        """
        Compute statistics from logs.
        
        Args:
            logs: List of LogEntry objects
            
        Returns:
            Statistics object
        """
        stats = Statistics()
        for log in logs:
            stats.increment(log.level)
        
        self.stats_store.update(stats)
        return stats
    
    def get_current_statistics(self) -> Statistics:
        """
        Get current statistics.
        
        Returns:
            Statistics object
        """
        return self.stats_store.get()
