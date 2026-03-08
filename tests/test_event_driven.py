"""Tests for event-driven architecture."""

import pytest
import time
from datetime import datetime

from src.common.models import LogEntry, LogLevel, Statistics, Configuration
from src.event_driven.events import (
    Event, EventType, LogReceivedEvent, LogParsedEvent,
    LogFilteredEvent, StatisticsUpdatedEvent
)
from src.event_driven.event_bus import EventBus
from src.event_driven.components import (
    LogReceiver, LogParserComponent, LogFilterComponent,
    StatisticsComponent, OutputComponent, EventDrivenAnalyzer
)


class TestEventTypes:
    """Tests for event types."""
    
    def test_log_received_event(self):
        """Test LogReceivedEvent."""
        log_text = "[2024-01-01T10:00:00] INFO: test"
        event = LogReceivedEvent(log_text)
        
        assert event.event_type == EventType.LOG_RECEIVED
        assert event.data == log_text
    
    def test_log_parsed_event(self):
        """Test LogParsedEvent."""
        log = LogEntry(datetime.now(), LogLevel.INFO, "test")
        event = LogParsedEvent(log)
        
        assert event.event_type == EventType.LOG_PARSED
        assert event.data == log
    
    def test_log_filtered_event(self):
        """Test LogFilteredEvent."""
        log = LogEntry(datetime.now(), LogLevel.INFO, "test")
        event = LogFilteredEvent(log)
        
        assert event.event_type == EventType.LOG_FILTERED
        assert event.data == log
    
    def test_statistics_updated_event(self):
        """Test StatisticsUpdatedEvent."""
        stats = Statistics()
        event = StatisticsUpdatedEvent(stats)
        
        assert event.event_type == EventType.STATISTICS_UPDATED
        assert event.data == stats


class TestEventBus:
    """Tests for EventBus."""
    
    def test_subscribe_and_publish(self):
        """Test subscribing and publishing events."""
        bus = EventBus()
        
        received_events = []
        
        def handler(event):
            received_events.append(event)
        
        bus.subscribe(EventType.LOG_RECEIVED, handler)
        bus.publish(LogReceivedEvent("test log"))
        
        time.sleep(0.1)  # Wait for async processing
        
        assert len(received_events) == 1
        assert received_events[0].data == "test log"
    
    def test_unsubscribe(self):
        """Test unsubscribing from events."""
        bus = EventBus()
        
        received_events = []
        
        def handler(event):
            received_events.append(event)
        
        bus.subscribe(EventType.LOG_RECEIVED, handler)
        bus.unsubscribe(EventType.LOG_RECEIVED, handler)
        bus.publish(LogReceivedEvent("test log"))
        
        time.sleep(0.1)
        
        assert len(received_events) == 0
    
    def test_multiple_subscribers(self):
        """Test multiple subscribers for same event."""
        bus = EventBus()
        
        received1 = []
        received2 = []
        
        def handler1(event):
            received1.append(event)
        
        def handler2(event):
            received2.append(event)
        
        bus.subscribe(EventType.LOG_RECEIVED, handler1)
        bus.subscribe(EventType.LOG_RECEIVED, handler2)
        bus.publish(LogReceivedEvent("test log"))
        
        time.sleep(0.1)
        
        assert len(received1) == 1
        assert len(received2) == 1
    
    def test_start_stop(self):
        """Test starting and stopping event bus."""
        bus = EventBus()
        
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.LOG_RECEIVED, handler)
        bus.start()
        bus.publish(LogReceivedEvent("test1"))
        
        time.sleep(0.1)
        
        bus.stop()
        bus.publish(LogReceivedEvent("test2"))
        
        time.sleep(0.1)
        
        # Only first event should be processed
        assert len(received) == 1


class TestLogReceiver:
    """Tests for LogReceiver."""
    
    def test_receive_log(self):
        """Test receiving a log."""
        bus = EventBus()
        receiver = LogReceiver(bus)
        
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.LOG_RECEIVED, handler)
        receiver.receive_log("[2024-01-01T10:00:00] INFO: test")
        
        time.sleep(0.1)
        
        assert len(received) == 1
        assert received[0].data == "[2024-01-01T10:00:00] INFO: test"


class TestLogParserComponent:
    """Tests for LogParserComponent."""
    
    def test_parse_log(self):
        """Test parsing a log."""
        bus = EventBus()
        parser = LogParserComponent(bus)
        
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.LOG_PARSED, handler)
        parser.handle_log_received(LogReceivedEvent("[2024-01-01T10:00:00] INFO: test"))
        
        time.sleep(0.1)
        
        assert len(received) == 1
        assert received[0].data.level == LogLevel.INFO
    
    def test_parse_invalid_log(self):
        """Test parsing invalid log."""
        bus = EventBus()
        parser = LogParserComponent(bus)
        
        # Should not raise exception, just log error
        parser.handle_log_received(LogReceivedEvent("invalid log format"))
        
        time.sleep(0.1)
        
        # No parsed event should be published
        # (error is logged but not published)


class TestLogFilterComponent:
    """Tests for LogFilterComponent."""
    
    def test_filter_by_level(self):
        """Test filtering by log level."""
        bus = EventBus()
        filter_comp = LogFilterComponent(bus, {LogLevel.INFO, LogLevel.WARN})
        
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.LOG_FILTERED, handler)
        
        # Publish parsed events
        log_info = LogEntry(datetime.now(), LogLevel.INFO, "info")
        log_error = LogEntry(datetime.now(), LogLevel.ERROR, "error")
        
        filter_comp.handle_log_parsed(LogParsedEvent(log_info))
        filter_comp.handle_log_parsed(LogParsedEvent(log_error))
        
        time.sleep(0.1)
        
        # Only INFO should pass through
        assert len(received) == 1
        assert received[0].data.level == LogLevel.INFO


class TestStatisticsComponent:
    """Tests for StatisticsComponent."""
    
    def test_update_statistics(self):
        """Test updating statistics."""
        bus = EventBus()
        stats_comp = StatisticsComponent(bus)
        
        received = []
        
        def handler(event):
            received.append(event)
        
        bus.subscribe(EventType.STATISTICS_UPDATED, handler)
        
        # Publish filtered events
        log_info = LogEntry(datetime.now(), LogLevel.INFO, "info")
        log_warn = LogEntry(datetime.now(), LogLevel.WARN, "warn")
        
        stats_comp.handle_log_filtered(LogFilteredEvent(log_info))
        stats_comp.handle_log_filtered(LogFilteredEvent(log_warn))
        
        time.sleep(0.1)
        
        # Statistics should be updated
        stats = stats_comp.get_statistics()
        assert stats.info_count == 1
        assert stats.warn_count == 1
    
    def test_reset_statistics(self):
        """Test resetting statistics."""
        bus = EventBus()
        stats_comp = StatisticsComponent(bus)
        
        # Update statistics
        log_info = LogEntry(datetime.now(), LogLevel.INFO, "info")
        stats_comp.handle_log_filtered(LogFilteredEvent(log_info))
        
        time.sleep(0.1)
        
        # Reset
        stats_comp.reset()
        
        stats = stats_comp.get_statistics()
        assert stats.total_count == 0


class TestOutputComponent:
    """Tests for OutputComponent."""
    
    def test_handle_statistics(self):
        """Test handling statistics update."""
        bus = EventBus()
        output = OutputComponent(bus, output_format="json")
        
        # Should not raise exception
        stats = Statistics()
        stats.info_count = 5
        output.handle_statistics_updated(StatisticsUpdatedEvent(stats))


class TestEventDrivenAnalyzer:
    """Tests for EventDrivenAnalyzer."""
    
    def test_run_analysis(self):
        """Test running full analysis."""
        config = Configuration(
            log_rate=100,
            info_ratio=0.7,
            warn_ratio=0.2,
            error_ratio=0.1
        )
        
        analyzer = EventDrivenAnalyzer(config)
        stats = analyzer.run(log_count=100)
        
        assert stats.total_count == 100
        assert stats.info_count > 0
        assert stats.warn_count >= 0
        assert stats.error_count >= 0
    
    def test_stop_analyzer(self):
        """Test stopping analyzer."""
        config = Configuration()
        analyzer = EventDrivenAnalyzer(config)
        
        analyzer.stop()
        
        assert analyzer.running == False
