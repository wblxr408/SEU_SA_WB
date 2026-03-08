"""Core data models for the log analysis system."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import threading


class LogLevel(Enum):
    """Log level enumeration."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    FATAL = "FATAL"


@dataclass
class LogEntry:
    """A single log entry."""
    timestamp: datetime
    level: LogLevel
    message: str
    
    def __str__(self) -> str:
        """Format as standard log text."""
        return f"[{self.timestamp.isoformat()}] {self.level.value}: {self.message}"


@dataclass
class Statistics:
    """Log statistics data."""
    debug_count: int = 0
    info_count: int = 0
    warn_count: int = 0
    error_count: int = 0
    fatal_count: int = 0
    total_count: int = 0
    throughput: float = 0.0  # logs/second
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    
    def increment(self, level: LogLevel) -> None:
        """Thread-safe increment of log count."""
        with self._lock:
            if level == LogLevel.DEBUG:
                self.debug_count += 1
            elif level == LogLevel.INFO:
                self.info_count += 1
            elif level == LogLevel.WARN:
                self.warn_count += 1
            elif level == LogLevel.ERROR:
                self.error_count += 1
            elif level == LogLevel.FATAL:
                self.fatal_count += 1
            self.total_count += 1
    
    def reset(self) -> None:
        """Reset all counters to zero."""
        with self._lock:
            self.debug_count = 0
            self.info_count = 0
            self.warn_count = 0
            self.error_count = 0
            self.fatal_count = 0
            self.total_count = 0
            self.throughput = 0.0
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        with self._lock:
            return {
                "debug": self.debug_count,
                "info": self.info_count,
                "warn": self.warn_count,
                "error": self.error_count,
                "fatal": self.fatal_count,
                "total": self.total_count,
                "throughput": self.throughput
            }


@dataclass
class Configuration:
    """System configuration."""
    log_rate: int = 100  # logs per second
    debug_ratio: float = 0.1
    info_ratio: float = 0.5
    warn_ratio: float = 0.2
    error_ratio: float = 0.15
    fatal_ratio: float = 0.05
    filter_levels: Optional[list[LogLevel]] = None
    output_format: str = "json"  # json or text
    
    def __post_init__(self):
        if self.filter_levels is None:
            self.filter_levels = list(LogLevel)
        
        # Validate ratios
        total_ratio = (self.debug_ratio + self.info_ratio + self.warn_ratio + 
                      self.error_ratio + self.fatal_ratio)
        if abs(total_ratio - 1.0) > 0.01:
            raise ValueError(f"Level ratios must sum to 1.0, got {total_ratio}")
        
        # Validate log_rate
        if self.log_rate <= 0:
            raise ValueError(f"log_rate must be positive, got {self.log_rate}")
