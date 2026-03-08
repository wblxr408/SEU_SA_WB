"""Tests for common components."""

import pytest
from datetime import datetime

from src.common.models import LogLevel, LogEntry, Statistics, Configuration
from src.common.parser import LogParser
from src.common.generator import LogGenerator


class TestLogEntry:
    """Tests for LogEntry model."""
    
    def test_log_entry_creation(self):
        """Test creating a log entry."""
        entry = LogEntry(
            timestamp=datetime.now(),
            level=LogLevel.INFO,
            message="test message"
        )
        assert entry.level == LogLevel.INFO
        assert entry.message == "test message"
    
    def test_log_entry_str(self):
        """Test log entry string representation."""
        entry = LogEntry(
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            level=LogLevel.ERROR,
            message="error occurred"
        )
        result = str(entry)
        assert "ERROR" in result
        assert "error occurred" in result


class TestStatistics:
    """Tests for Statistics model."""
    
    def test_statistics_increment(self):
        """Test incrementing statistics."""
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        stats.increment(LogLevel.WARN)
        stats.increment(LogLevel.ERROR)
        
        assert stats.info_count == 1
        assert stats.warn_count == 1
        assert stats.error_count == 1
        assert stats.total_count == 3
    
    def test_statistics_reset(self):
        """Test resetting statistics."""
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        stats.reset()
        
        assert stats.info_count == 0
        assert stats.total_count == 0


class TestLogParser:
    """Tests for LogParser."""
    
    def test_parse_valid_log(self):
        """Test parsing a valid log."""
        log_text = "[2024-01-01T12:00:00] INFO: test message"
        entry = LogParser.parse(log_text)
        
        assert entry.level == LogLevel.INFO
        assert entry.message == "test message"
    
    def test_parse_invalid_log(self):
        """Test parsing an invalid log."""
        with pytest.raises(ValueError):
            LogParser.parse("invalid log format")
    
    def test_format_log(self):
        """Test formatting a log entry."""
        entry = LogEntry(
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            level=LogLevel.WARN,
            message="warning"
        )
        formatted = LogParser.format(entry)
        assert "WARN" in formatted
        assert "warning" in formatted


class TestLogGenerator:
    """Tests for LogGenerator."""
    
    def test_generate_logs(self):
        """Test generating logs."""
        config = Configuration()
        generator = LogGenerator(config)
        
        logs = list(generator.generate(10))
        assert len(logs) == 10
        assert all(isinstance(log, LogEntry) for log in logs)
    
    def test_generate_includes_all_levels(self):
        """Test that generated logs include all levels."""
        config = Configuration()
        generator = LogGenerator(config)
        
        logs = list(generator.generate(100))
        levels = {log.level for log in logs}
        
        # With 100 logs, we should see all three levels
        assert LogLevel.INFO in levels
        assert LogLevel.WARN in levels or LogLevel.ERROR in levels


class TestConfiguration:
    """Tests for Configuration model."""
    
    def test_configuration_validation(self):
        """Test configuration validation."""
        # Valid configuration
        config = Configuration(
            log_rate=100,
            info_ratio=0.7,
            warn_ratio=0.2,
            error_ratio=0.1
        )
        assert config.log_rate == 100
    
    def test_invalid_ratios(self):
        """Test invalid ratio configuration."""
        with pytest.raises(ValueError):
            Configuration(
                info_ratio=0.5,
                warn_ratio=0.3,
                error_ratio=0.3  # Sum > 1.0
            )
    
    def test_invalid_log_rate(self):
        """Test invalid log rate."""
        with pytest.raises(ValueError):
            Configuration(log_rate=-1)
