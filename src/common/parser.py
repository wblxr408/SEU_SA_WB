"""Log parser and formatter."""

import re
from datetime import datetime
from typing import Optional

from .models import LogEntry, LogLevel


class LogParser:
    """Parser for log entries."""
    
    # Pattern: [timestamp] LEVEL: message
    LOG_PATTERN = re.compile(r'^\[([^\]]+)\]\s+(\w+):\s+(.+)$')
    
    @staticmethod
    def parse(log_text: str, line_number: Optional[int] = None) -> LogEntry:
        """
        Parse log text into LogEntry object.
        
        Args:
            log_text: Raw log text in format [timestamp] LEVEL: message
            line_number: Optional line number for error reporting
            
        Returns:
            LogEntry object
            
        Raises:
            ValueError: If log format is incorrect
        """
        match = LogParser.LOG_PATTERN.match(log_text.strip())
        if not match:
            error_msg = f"Invalid log format: expected '[timestamp] LEVEL: message'"
            if line_number is not None:
                error_msg += f" at line {line_number}"
            raise ValueError(error_msg)
        
        timestamp_str, level_str, message = match.groups()
        
        # Parse timestamp
        try:
            timestamp = datetime.fromisoformat(timestamp_str)
        except ValueError as e:
            error_msg = f"Invalid timestamp format: {timestamp_str}"
            if line_number is not None:
                error_msg += f" at line {line_number}"
            raise ValueError(error_msg) from e
        
        # Parse log level
        try:
            level = LogLevel[level_str]
        except KeyError:
            valid_levels = ", ".join([l.value for l in LogLevel])
            error_msg = f"Invalid log level: {level_str}. Valid levels: {valid_levels}"
            if line_number is not None:
                error_msg += f" at line {line_number}"
            raise ValueError(error_msg)
        
        return LogEntry(timestamp=timestamp, level=level, message=message)
    
    @staticmethod
    def format(log_entry: LogEntry) -> str:
        """
        Format LogEntry as text.
        
        Args:
            log_entry: LogEntry object
            
        Returns:
            Formatted log text
        """
        return str(log_entry)
