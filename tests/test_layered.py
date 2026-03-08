"""Tests for layered architecture."""

import pytest
from datetime import datetime

from src.common.models import LogEntry, LogLevel, Statistics, Configuration
from src.layered.data import LogRepository, StatisticsStore
from src.layered.business import LogParserService, LogFilterService, StatisticsAggregator
from src.layered.presentation import InputHandler, OutputFormatter


class TestLogRepository:
    """Tests for LogRepository."""
    
    def test_save_and_retrieve(self):
        """Test saving and retrieving logs."""
        repo = LogRepository()
        
        log = LogEntry(datetime.now(), LogLevel.INFO, "test")
        repo.save(log)
        
        retrieved = repo.get_all()
        assert len(retrieved) == 1
        assert retrieved[0].message == "test"
    
    def test_clear(self):
        """Test clearing repository."""
        repo = LogRepository()
        
        repo.save(LogEntry(datetime.now(), LogLevel.INFO, "test1"))
        repo.save(LogEntry(datetime.now(), LogLevel.WARN, "test2"))
        
        repo.clear()
        
        assert len(repo.get_all()) == 0


class TestStatisticsStore:
    """Tests for StatisticsStore."""
    
    def test_update_and_get(self):
        """Test updating and retrieving statistics."""
        store = StatisticsStore()
        
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        stats.increment(LogLevel.WARN)
        
        store.update(stats)
        
        retrieved = store.get()
        assert retrieved.info_count == 1
        assert retrieved.warn_count == 1
    
    def test_reset(self):
        """Test resetting statistics."""
        store = StatisticsStore()
        
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        store.update(stats)
        
        store.reset()
        
        retrieved = store.get()
        assert retrieved.total_count == 0


class TestLogParserService:
    """Tests for LogParserService."""
    
    def test_parse_and_save(self):
        """Test parsing and saving logs."""
        repo = LogRepository()
        service = LogParserService(repo)
        
        log = service.parse_and_save("[2024-01-01T10:00:00] INFO: test")
        
        assert log.level == LogLevel.INFO
        assert log.message == "test"
        
        retrieved = repo.get_all()
        assert len(retrieved) == 1
    
    def test_parse_invalid_log(self):
        """Test parsing invalid log raises error."""
        repo = LogRepository()
        service = LogParserService(repo)
        
        with pytest.raises(ValueError):
            service.parse_and_save("invalid log format")


class TestLogFilterService:
    """Tests for LogFilterService."""
    
    def test_filter_by_levels(self):
        """Test filtering logs by levels."""
        repo = LogRepository()
        service = LogFilterService(repo)
        
        repo.save(LogEntry(datetime.now(), LogLevel.INFO, "info"))
        repo.save(LogEntry(datetime.now(), LogLevel.WARN, "warn"))
        repo.save(LogEntry(datetime.now(), LogLevel.ERROR, "error"))
        
        result = service.filter_by_levels({LogLevel.INFO, LogLevel.WARN})
        
        assert len(result) == 2
        assert all(log.level in {LogLevel.INFO, LogLevel.WARN} for log in result)


class TestStatisticsAggregator:
    """Tests for StatisticsAggregator."""
    
    def test_compute_statistics(self):
        """Test computing statistics from logs."""
        repo = LogRepository()
        stats_store = StatisticsStore()
        aggregator = StatisticsAggregator(repo, stats_store)
        
        logs = [
            LogEntry(datetime.now(), LogLevel.INFO, "info1"),
            LogEntry(datetime.now(), LogLevel.INFO, "info2"),
            LogEntry(datetime.now(), LogLevel.WARN, "warn1"),
            LogEntry(datetime.now(), LogLevel.ERROR, "error1")
        ]
        
        stats = aggregator.compute_statistics(logs)
        
        assert stats.info_count == 2
        assert stats.warn_count == 1
        assert stats.error_count == 1
        assert stats.total_count == 4
    
    def test_get_current_statistics(self):
        """Test getting current statistics."""
        repo = LogRepository()
        stats_store = StatisticsStore()
        aggregator = StatisticsAggregator(repo, stats_store)
        
        stats = Statistics()
        stats.increment(LogLevel.INFO)
        stats_store.update(stats)
        
        current = aggregator.get_current_statistics()
        assert current.info_count == 1


class TestInputHandler:
    """Tests for InputHandler."""
    
    def test_process_log(self):
        """Test processing a single log."""
        repo = LogRepository()
        stats_store = StatisticsStore()
        
        from src.layered.business import LogParser, LogFilter, StatisticsAggregator
        
        parser = LogParser()
        filter_comp = LogFilter([LogLevel.INFO, LogLevel.WARN])
        aggregator = StatisticsAggregator(stats_store)
        handler = InputHandler(parser, filter_comp, aggregator, repo)
        
        handler.process_log("[2024-01-01T10:00:00] INFO: test")
        
        logs = repo.get_all()
        assert len(logs) == 1
        assert logs[0].level == LogLevel.INFO


class TestOutputFormatter:
    """Tests for OutputFormatter."""
    
    def test_format_output_json(self):
        """Test formatting output in JSON format."""
        formatter = OutputFormatter(output_format="json")
        
        stats = Statistics()
        stats.info_count = 5
        stats.warn_count = 3
        stats.error_count = 1
        
        output = formatter.format(stats)
        
        assert '"info": 5' in output
        assert '"warn": 3' in output
        assert '"error": 1' in output
    
    def test_format_output_text(self):
        """Test formatting output in text format."""
        formatter = OutputFormatter(output_format="text")
        
        stats = Statistics()
        stats.info_count = 5
        stats.warn_count = 3
        stats.error_count = 1
        
        output = formatter.format(stats)
        
        assert "INFO: 5" in output
        assert "WARN: 3" in output
        assert "ERROR: 1" in output
