"""Components for event-driven architecture."""

from typing import Set
from ..common.models import LogEntry, LogLevel, Statistics, Configuration
from ..common.parser import LogParser
from ..common.generator import LogGenerator
from ..common.error_handler import get_error_handler
from .event_bus import EventBus
from .events import (Event, EventType, LogReceivedEvent, LogParsedEvent,
                     LogFilteredEvent, StatisticsUpdatedEvent)


class LogReceiver:
    """Component for receiving logs and publishing events."""
    
    def __init__(self, event_bus: EventBus):
        """
        Initialize log receiver.
        
        Args:
            event_bus: EventBus for publishing events
        """
        self.event_bus = event_bus
    
    def receive_log(self, log_text: str) -> None:
        """
        Receive a log and publish event.
        
        Args:
            log_text: Raw log text
        """
        event = LogReceivedEvent(log_text)
        self.event_bus.publish(event)


class LogParserComponent:
    """Component for parsing logs."""
    
    def __init__(self, event_bus: EventBus):
        """
        Initialize parser component.
        
        Args:
            event_bus: EventBus for subscribing and publishing
        """
        self.event_bus = event_bus
        self.event_bus.subscribe(EventType.LOG_RECEIVED, self.handle_log_received)
    
    def handle_log_received(self, event: Event) -> None:
        """
        Handle log received event.
        
        Args:
            event: LogReceivedEvent
        """
        error_handler = get_error_handler()
        error_handler.increment_processed()
        
        try:
            log_entry = LogParser.parse(event.data)
            parsed_event = LogParsedEvent(log_entry)
            self.event_bus.publish(parsed_event)
        except ValueError as e:
            error_handler.handle_parse_error(event.data, e)
        except Exception as e:
            error_handler.handle_component_error(e, 'LogParserComponent', event.data)


class LogFilterComponent:
    """Component for filtering logs."""
    
    def __init__(self, event_bus: EventBus, filter_levels: Set[LogLevel]):
        """
        Initialize filter component.
        
        Args:
            event_bus: EventBus for subscribing and publishing
            filter_levels: Set of log levels to pass through
        """
        self.event_bus = event_bus
        self.filter_levels = filter_levels
        self.event_bus.subscribe(EventType.LOG_PARSED, self.handle_log_parsed)
    
    def handle_log_parsed(self, event: Event) -> None:
        """
        Handle log parsed event.
        
        Args:
            event: LogParsedEvent
        """
        error_handler = get_error_handler()
        
        try:
            log_entry: LogEntry = event.data
            if log_entry.level in self.filter_levels:
                filtered_event = LogFilteredEvent(log_entry)
                self.event_bus.publish(filtered_event)
        except Exception as e:
            error_handler.handle_filter_error(str(event.data), e, 'LogFilterComponent')


class StatisticsComponent:
    """Component for computing statistics."""
    
    def __init__(self, event_bus: EventBus):
        """
        Initialize statistics component.
        
        Args:
            event_bus: EventBus for subscribing and publishing
        """
        self.event_bus = event_bus
        self.stats = Statistics()
        self.error_handler = get_error_handler()
        self.event_bus.subscribe(EventType.LOG_FILTERED, self.handle_log_filtered)
    
    def handle_log_filtered(self, event: Event) -> None:
        """
        Handle log filtered event with fault tolerance.
        
        Args:
            event: LogFilteredEvent
        """
        try:
            log_entry: LogEntry = event.data
            self.stats.increment(log_entry.level)
            
            # 检查错误率阈值
            self.error_handler.check_error_threshold(threshold=0.05)
            
            stats_event = StatisticsUpdatedEvent(self.stats)
            self.event_bus.publish(stats_event)
        except Exception as e:
            # 组件容错：记录错误但不崩溃
            self.error_handler.handle_component_error(e, 'StatisticsComponent', str(event.data))
            # 尝试恢复：重新初始化统计对象
            try:
                self.stats = Statistics()
                print("⚠️  StatisticsComponent 已恢复")
            except Exception:
                pass
    
    def get_statistics(self) -> Statistics:
        """Get current statistics."""
        return self.stats
    
    def reset(self) -> None:
        """Reset statistics."""
        self.stats.reset()
        self.error_handler.reset()


class OutputComponent:
    """Component for output display."""
    
    def __init__(self, event_bus: EventBus, output_format: str = "json"):
        """
        Initialize output component.
        
        Args:
            event_bus: EventBus for subscribing
            output_format: Output format ("json" or "text")
        """
        self.event_bus = event_bus
        self.output_format = output_format
        self.event_bus.subscribe(EventType.STATISTICS_UPDATED, self.handle_statistics_updated)
    
    def handle_statistics_updated(self, event: Event) -> None:
        """
        Handle statistics updated event.
        
        Args:
            event: StatisticsUpdatedEvent
        """
        stats: Statistics = event.data
        # In real system, would display output
        # For now, just consume the event
        pass


class EventDrivenAnalyzer:
    """Event-driven architecture log analyzer."""
    
    def __init__(self, config: Configuration):
        """
        Initialize analyzer.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.generator = LogGenerator(config)
        
        # Initialize event bus and components
        self.event_bus = EventBus()
        
        filter_levels = set(config.filter_levels) if config.filter_levels else set(LogLevel)
        
        self.receiver = LogReceiver(self.event_bus)
        self.parser = LogParserComponent(self.event_bus)
        self.filter = LogFilterComponent(self.event_bus, filter_levels)
        self.statistics = StatisticsComponent(self.event_bus)
        self.output = OutputComponent(self.event_bus, config.output_format)
        
        self.running = False
    
    def run(self, log_count: int = 100) -> Statistics:
        """
        Run log analysis.
        
        Args:
            log_count: Number of logs to process
            
        Returns:
            Final statistics
        """
        self.running = True
        self.statistics.reset()
        self.event_bus.start()
        
        # Generate and receive logs
        logs = self.generator.generate(log_count)
        for log in logs:
            if not self.running:
                break
            self.receiver.receive_log(str(log))
        
        # Wait for event processing to complete
        import time
        time.sleep(0.5)
        
        self.event_bus.stop()
        return self.statistics.get_statistics()
    
    def stop(self):
        """Stop the analyzer."""
        self.running = False
        self.event_bus.stop()
    
    def get_statistics(self) -> Statistics:
        """Get current statistics."""
        return self.statistics.get_statistics()
