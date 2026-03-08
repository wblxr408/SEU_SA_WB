"""Event definitions for event-driven architecture."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

from ..common.models import LogEntry, Statistics


class EventType(Enum):
    """Event type enumeration."""
    LOG_RECEIVED = "log_received"
    LOG_PARSED = "log_parsed"
    LOG_FILTERED = "log_filtered"
    STATISTICS_UPDATED = "statistics_updated"


@dataclass
class Event:
    """Base event class."""
    event_type: EventType
    data: Any
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class LogReceivedEvent(Event):
    """Event for received log text."""
    def __init__(self, log_text: str):
        super().__init__(
            event_type=EventType.LOG_RECEIVED,
            data=log_text
        )


@dataclass
class LogParsedEvent(Event):
    """Event for parsed log entry."""
    def __init__(self, log_entry: LogEntry):
        super().__init__(
            event_type=EventType.LOG_PARSED,
            data=log_entry
        )


@dataclass
class LogFilteredEvent(Event):
    """Event for filtered log entry."""
    def __init__(self, log_entry: LogEntry):
        super().__init__(
            event_type=EventType.LOG_FILTERED,
            data=log_entry
        )


@dataclass
class StatisticsUpdatedEvent(Event):
    """Event for updated statistics."""
    def __init__(self, statistics: Statistics):
        super().__init__(
            event_type=EventType.STATISTICS_UPDATED,
            data=statistics
        )
