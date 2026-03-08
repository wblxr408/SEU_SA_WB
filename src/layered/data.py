"""Data access layer for layered architecture."""

from typing import List
from ..common.models import LogEntry, Statistics


class LogRepository:
    """Repository for log data storage and retrieval."""
    
    def __init__(self):
        """Initialize repository."""
        self.logs: List[LogEntry] = []
    
    def save(self, log: LogEntry) -> None:
        """
        Save a log entry.
        
        Args:
            log: LogEntry to save
        """
        self.logs.append(log)
    
    def get_all(self) -> List[LogEntry]:
        """
        Get all stored logs.
        
        Returns:
            List of all LogEntry objects
        """
        return self.logs.copy()
    
    def clear(self) -> None:
        """Clear all stored logs."""
        self.logs.clear()
    
    def count(self) -> int:
        """
        Get count of stored logs.
        
        Returns:
            Number of logs
        """
        return len(self.logs)


class StatisticsStore:
    """Store for statistics data."""
    
    def __init__(self):
        """Initialize store."""
        self.stats = Statistics()
    
    def update(self, stats: Statistics) -> None:
        """
        Update stored statistics.
        
        Args:
            stats: Statistics object
        """
        self.stats = stats
    
    def get(self) -> Statistics:
        """
        Get current statistics.
        
        Returns:
            Statistics object
        """
        return self.stats
    
    def reset(self) -> None:
        """Reset statistics to zero."""
        self.stats.reset()
