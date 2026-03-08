"""Pytest configuration and fixtures."""

import pytest
from datetime import datetime

from src.common.models import LogLevel, LogEntry, Configuration


@pytest.fixture
def sample_log_entry():
    """Create a sample log entry."""
    return LogEntry(
        timestamp=datetime(2024, 1, 1, 12, 0, 0),
        level=LogLevel.INFO,
        message="test message"
    )


@pytest.fixture
def default_config():
    """Create a default configuration."""
    return Configuration()


@pytest.fixture
def sample_logs():
    """Create a list of sample log entries."""
    return [
        LogEntry(datetime.now(), LogLevel.INFO, "info message"),
        LogEntry(datetime.now(), LogLevel.WARN, "warn message"),
        LogEntry(datetime.now(), LogLevel.ERROR, "error message"),
        LogEntry(datetime.now(), LogLevel.INFO, "another info"),
        LogEntry(datetime.now(), LogLevel.ERROR, "another error"),
    ]
