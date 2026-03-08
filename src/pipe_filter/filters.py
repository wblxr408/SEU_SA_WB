"""Filters for pipe-filter architecture."""

from typing import Iterator, Set
from datetime import datetime

from ..common.models import LogEntry, LogLevel, Statistics
from ..common.parser import LogParser
from ..common.error_handler import get_error_handler


def parse_filter(log_texts: Iterator[str]) -> Iterator[LogEntry]:
    """
    Parse raw log texts into LogEntry objects.
    
    Args:
        log_texts: Iterator of raw log text strings
        
    Yields:
        LogEntry objects (skips invalid logs)
    """
    error_handler = get_error_handler()
    line_number = 0
    
    for log_text in log_texts:
        line_number += 1
        error_handler.increment_processed()
        
        try:
            yield LogParser.parse(log_text, line_number)
        except ValueError as e:
            # 记录错误但继续处理
            error_handler.handle_parse_error(log_text, e, line_number)
            continue
        except Exception as e:
            # 处理其他未预期的错误
            error_handler.handle_component_error(e, 'parse_filter', log_text)
            continue


def level_filter(filter_levels: Set[LogLevel]):
    """
    Create a filter that only passes logs of specified levels.
    
    Args:
        filter_levels: Set of log levels to pass through
        
    Returns:
        Filter function
    """
    def filter_func(logs: Iterator[LogEntry]) -> Iterator[LogEntry]:
        """Filter logs by level."""
        error_handler = get_error_handler()
        
        for log in logs:
            try:
                if log.level in filter_levels:
                    yield log
            except Exception as e:
                error_handler.handle_filter_error(str(log), e, 'level_filter')
                continue
    
    return filter_func


def aggregate_filter(logs: Iterator[LogEntry]) -> Iterator[tuple[LogEntry, Statistics]]:
    """
    Aggregate log statistics.
    
    Args:
        logs: Iterator of LogEntry objects
        
    Yields:
        Tuples of (LogEntry, current Statistics)
    """
    stats = Statistics()
    start_time = datetime.now()
    
    for log in logs:
        stats.increment(log.level)
        
        # Calculate throughput
        elapsed = (datetime.now() - start_time).total_seconds()
        if elapsed > 0:
            stats.throughput = stats.total_count / elapsed
        
        yield (log, stats)


def output_filter(log_stats: Iterator[tuple[LogEntry, Statistics]], 
                  output_format: str = "json") -> Iterator[str]:
    """
    Format output for display.
    
    Args:
        log_stats: Iterator of (LogEntry, Statistics) tuples
        output_format: Output format ("json" or "text")
        
    Yields:
        Formatted output strings
    """
    for log, stats in log_stats:
        if output_format == "json":
            import json
            output = json.dumps({
                "log": str(log),
                "statistics": stats.to_dict()
            })
        else:  # text
            output = f"{log} | Stats: {stats.to_dict()}"
        
        yield output
