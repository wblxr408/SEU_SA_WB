"""Tests for pipe-filter architecture."""

import pytest
from typing import Iterator
from datetime import datetime

from src.common.models import LogEntry, LogLevel, Statistics, Configuration
from src.pipe_filter.filters import (
    parse_filter, level_filter, aggregate_filter, output_filter
)
from src.pipe_filter.pipeline import pipeline, run_pipeline


class TestParseFilter:
    """Tests for parse_filter function."""
    
    def test_parse_valid_logs(self):
        """Test parsing valid log entries."""
        logs = [
            "[2024-01-01T10:00:00] INFO: test message",
            "[2024-01-01T10:01:00] WARN: warning message",
            "[2024-01-01T10:02:00] ERROR: error message"
        ]
        
        result = list(parse_filter(iter(logs)))
        
        assert len(result) == 3
        assert result[0].level == LogLevel.INFO
        assert result[1].level == LogLevel.WARN
        assert result[2].level == LogLevel.ERROR
    
    def test_parse_invalid_logs_skipped(self):
        """Test that invalid logs are skipped."""
        logs = [
            "[2024-01-01T10:00:00] INFO: valid message",
            "invalid log format",
            "[2024-01-01T10:02:00] ERROR: another valid message"
        ]
        
        result = list(parse_filter(iter(logs)))
        
        assert len(result) == 2
    
    def test_parse_empty_input(self):
        """Test parsing empty input."""
        result = list(parse_filter(iter([])))
        assert result == []


class TestLevelFilter:
    """Tests for level_filter function."""
    
    def test_filter_single_level(self):
        """Test filtering by single level."""
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "info"),
            LogEntry(datetime.now(), LogLevel.WARN, "warn"),
            LogEntry(datetime.now(), LogLevel.ERROR, "error")
        ]
        
        result = list(level_filter({LogLevel.INFO})(iter(logs)))
        
        assert len(result) == 1
        assert result[0].level == LogLevel.INFO
    
    def test_filter_multiple_levels(self):
        """Test filtering by multiple levels."""
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "info"),
            LogEntry(datetime.now(), LogLevel.WARN, "warn"),
            LogEntry(datetime.now(), LogLevel.ERROR, "error")
        ]
        
        result = list(level_filter({LogLevel.INFO, LogLevel.WARN})(iter(logs)))
        
        assert len(result) == 2
        assert all(log.level in {LogLevel.INFO, LogLevel.WARN} for log in result)
    
    def test_filter_empty_input(self):
        """Test filtering empty input."""
        result = list(level_filter({LogLevel.INFO})(iter([])))
        assert result == []


class TestAggregateFilter:
    """Tests for aggregate_filter function."""
    
    def test_aggregate_counts(self):
        """Test that aggregation counts are correct."""
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "info1"),
            LogEntry(datetime.now(), LogLevel.INFO, "info2"),
            LogEntry(datetime.now(), LogLevel.WARN, "warn1"),
            LogEntry(datetime.now(), LogLevel.ERROR, "error1")
        ]
        
        result = list(aggregate_filter(iter(logs)))
        
        assert len(result) == 4
        # Check that statistics are updated correctly
        for log, stats in result:
            if log.level == LogLevel.INFO:
                assert stats.info_count == 1 or stats.info_count == 2
            elif log.level == LogLevel.WARN:
                assert stats.warn_count == 1
            elif log.level == LogLevel.ERROR:
                assert stats.error_count == 1


class TestOutputFilter:
    """Tests for output_filter function."""
    
    def test_output_json_format(self):
        """Test JSON output format."""
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "test")
        ]
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        
        result = list(output_filter(iter([(logs[0], stats)]), output_format="json"))
        
        assert len(result) == 1
        assert '"log"' in result[0]
        assert '"statistics"' in result[0]
    
    def test_output_text_format(self):
        """Test text output format."""
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "test")
        ]
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        
        result = list(output_filter(iter([(logs[0], stats)]), output_format="text"))
        
        assert len(result) == 1
        assert "Stats:" in result[0]


class TestPipeline:
    """Tests for pipeline assembly."""
    
    def test_pipeline_assembly(self):
        """Test that pipeline can be assembled."""
        config = Configuration()
        
        pipe = pipeline(config)
        
        assert callable(pipe)
    
    def test_run_pipeline(self):
        """Test running a complete pipeline."""
        config = Configuration()
        stats = Statistics()
        
        logs = [
            "[2024-01-01T10:00:00] INFO: test message",
            "[2024-01-01T10:01:00] WARN: warning message",
            "[2024-01-01T10:02:00] ERROR: error message"
        ]
        
        result = run_pipeline(logs, config, stats)
        
        assert len(result) == 3
        assert stats.total_count == 3


class TestIntegration:
    """Integration tests for pipe-filter architecture."""
    
    def test_full_pipeline_with_config(self):
        """Test full pipeline with configuration."""
        config = Configuration(
            log_rate=100,
            info_ratio=0.5,
            warn_ratio=0.3,
            error_ratio=0.2,
            filter_levels=[LogLevel.INFO, LogLevel.WARN]
        )
        stats = Statistics()
        
        logs = [
            "[2024-01-01T10:00:00] INFO: info1",
            "[2024-01-01T10:01:00] INFO: info2",
            "[2024-01-01T10:02:00] WARN: warn1",
            "[2024-01-01T10:03:00] ERROR: error1",
            "[2024-01-01T10:04:00] WARN: warn2"
        ]
        
        result = run_pipeline(logs, config, stats)
        
        # Filtered logs should only include INFO and WARN
        assert len(result) == 4
        assert stats.total_count == 4
        assert stats.info_count == 2
        assert stats.warn_count == 2
        assert stats.error_count == 0
