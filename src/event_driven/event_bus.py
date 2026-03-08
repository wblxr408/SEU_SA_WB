"""Event bus implementation for event-driven architecture."""

from queue import Queue, Empty
from threading import Thread
from typing import Callable, Dict, List

from .events import Event, EventType


class EventBus:
    """Event bus for asynchronous event distribution."""
    
    def __init__(self):
        """Initialize event bus."""
        self.queue: Queue = Queue()
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.running = False
        self.worker_thread: Thread = None
    
    def subscribe(self, event_type: EventType, handler: Callable[[Event], None]) -> None:
        """
        Subscribe to an event type.
        
        Args:
            event_type: Type of event to subscribe to
            handler: Callback function to handle events
        """
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
    
    def unsubscribe(self, event_type: EventType, handler: Callable[[Event], None]) -> None:
        """
        Unsubscribe from an event type.
        
        Args:
            event_type: Type of event to unsubscribe from
            handler: Callback function to remove
        """
        if event_type in self.subscribers:
            try:
                self.subscribers[event_type].remove(handler)
            except ValueError:
                pass  # Handler not in list
    
    def publish(self, event: Event) -> None:
        """
        Publish an event to the bus.
        
        Args:
            event: Event to publish
        """
        self.queue.put(event)
    
    def start(self) -> None:
        """Start event processing."""
        if self.running:
            return
        
        self.running = True
        self.worker_thread = Thread(target=self._process_events, daemon=True)
        self.worker_thread.start()
    
    def stop(self) -> None:
        """Stop event processing."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=1.0)
    
    def _process_events(self) -> None:
        """Process events from the queue."""
        while self.running:
            try:
                event = self.queue.get(timeout=0.1)
                handlers = self.subscribers.get(event.event_type, [])
                
                for handler in handlers:
                    try:
                        handler(event)
                    except Exception as e:
                        print(f"Handler error for {event.event_type}: {e}")
                
                self.queue.task_done()
            except Empty:
                continue
            except Exception as e:
                print(f"Event processing error: {e}")
