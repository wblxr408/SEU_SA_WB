"""Log generator for simulating log streams."""

import random
from datetime import datetime
from typing import Iterator

from .models import LogEntry, LogLevel, Configuration


class LogGenerator:
    """Generator for simulated log streams."""
    
    # Sample log messages for each level
    DEBUG_MESSAGES = [
        "variable value: x=10",
        "entering function",
        "loop iteration 5",
        "cache lookup",
        "parsing configuration"
    ]
    
    INFO_MESSAGES = [
        "user login successful",
        "request processed",
        "cache hit",
        "connection established",
        "task completed"
    ]
    
    WARN_MESSAGES = [
        "disk usage high",
        "slow query detected",
        "retry attempt",
        "deprecated API used",
        "connection timeout"
    ]
    
    ERROR_MESSAGES = [
        "database connection failed",
        "authentication failed",
        "file not found",
        "permission denied",
        "service unavailable"
    ]
    
    FATAL_MESSAGES = [
        "system crash imminent",
        "out of memory",
        "critical service failure",
        "data corruption detected",
        "unrecoverable error"
    ]
    
    def __init__(self, config: Configuration):
        """
        Initialize log generator.
        
        Args:
            config: Configuration object
        """
        self.config = config
        
        # Build weighted level choices
        self.level_weights = [
            (LogLevel.DEBUG, config.debug_ratio),
            (LogLevel.INFO, config.info_ratio),
            (LogLevel.WARN, config.warn_ratio),
            (LogLevel.ERROR, config.error_ratio),
            (LogLevel.FATAL, config.fatal_ratio)
        ]
    
    def generate(self, count: int) -> Iterator[LogEntry]:
        """
        Generate specified number of logs.
        
        Args:
            count: Number of logs to generate
            
        Yields:
            LogEntry objects
        """
        levels = [level for level, _ in self.level_weights]
        weights = [weight for _, weight in self.level_weights]
        
        for _ in range(count):
            # Select level based on configured ratios
            level = random.choices(levels, weights=weights)[0]
            
            # Select message based on level
            if level == LogLevel.DEBUG:
                message = random.choice(self.DEBUG_MESSAGES)
            elif level == LogLevel.INFO:
                message = random.choice(self.INFO_MESSAGES)
            elif level == LogLevel.WARN:
                message = random.choice(self.WARN_MESSAGES)
            elif level == LogLevel.ERROR:
                message = random.choice(self.ERROR_MESSAGES)
            else:  # FATAL
                message = random.choice(self.FATAL_MESSAGES)
            
            yield LogEntry(
                timestamp=datetime.now(),
                level=level,
                message=message
            )
    
    def generate_stream(self) -> Iterator[LogEntry]:
        """
        Generate infinite log stream.
        
        Yields:
            LogEntry objects
        """
        while True:
            yield from self.generate(1)
