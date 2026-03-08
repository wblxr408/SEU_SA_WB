"""API routes for log analysis system."""

from enum import Enum
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from ..common.models import Configuration, Statistics
from ..common.config import ConfigManager
from ..pipe_filter.pipeline import PipeFilterAnalyzer
from ..layered.presentation import LayeredAnalyzer
from ..event_driven.components import EventDrivenAnalyzer

router = APIRouter()

# Global state for analyzers
analyzers: Dict[str, Any] = {}


class ArchitectureType(str, Enum):
    """Architecture type enumeration."""
    PIPE_FILTER = "pipe_filter"
    LAYERED = "layered"
    EVENT_DRIVEN = "event_driven"


class StartRequest(BaseModel):
    """Request model for starting analysis."""
    architecture: ArchitectureType
    log_count: int = 100
    config: Dict[str, Any] = None


class StatisticsResponse(BaseModel):
    """Response model for statistics."""
    info: int
    warn: int
    error: int
    total: int
    throughput: float


def create_analyzer(architecture: ArchitectureType, config: Configuration):
    """Create analyzer instance based on architecture type."""
    if architecture == ArchitectureType.PIPE_FILTER:
        return PipeFilterAnalyzer(config)
    elif architecture == ArchitectureType.LAYERED:
        return LayeredAnalyzer(config)
    elif architecture == ArchitectureType.EVENT_DRIVEN:
        return EventDrivenAnalyzer(config)
    else:
        raise ValueError(f"Unknown architecture: {architecture}")


@router.post("/start")
async def start_analysis(request: StartRequest, background_tasks: BackgroundTasks):
    """
    Start log analysis.
    
    Args:
        request: Start request with architecture and config
        background_tasks: FastAPI background tasks
        
    Returns:
        Status message
    """
    # Load or create configuration
    if request.config:
        config = Configuration(**request.config)
    else:
        config = ConfigManager.get_default()
    
    # Create analyzer
    analyzer = create_analyzer(request.architecture, config)
    analyzers[request.architecture.value] = analyzer
    
    # Run analysis in background
    def run_analysis():
        analyzer.run(request.log_count)
    
    background_tasks.add_task(run_analysis)
    
    return {
        "status": "started",
        "architecture": request.architecture.value,
        "log_count": request.log_count
    }


@router.get("/statistics/{architecture}")
async def get_statistics(architecture: ArchitectureType) -> StatisticsResponse:
    """
    Get real-time statistics.
    
    Args:
        architecture: Architecture type
        
    Returns:
        Statistics response
    """
    if architecture.value not in analyzers:
        raise HTTPException(status_code=404, detail="Analyzer not found. Start analysis first.")
    
    analyzer = analyzers[architecture.value]
    stats = analyzer.get_statistics()
    
    return StatisticsResponse(
        info=stats.info_count,
        warn=stats.warn_count,
        error=stats.error_count,
        total=stats.total_count,
        throughput=stats.throughput
    )


@router.post("/stop/{architecture}")
async def stop_analysis(architecture: ArchitectureType):
    """
    Stop log analysis.
    
    Args:
        architecture: Architecture type
        
    Returns:
        Status message
    """
    if architecture.value not in analyzers:
        raise HTTPException(status_code=404, detail="Analyzer not found")
    
    analyzer = analyzers[architecture.value]
    analyzer.stop()
    
    return {
        "status": "stopped",
        "architecture": architecture.value
    }


@router.get("/metrics")
async def get_metrics():
    """
    Get quality metrics for all architectures.
    
    Returns:
        Metrics data
    """
    # Placeholder for metrics implementation
    return {
        "pipe_filter": {
            "components": 5,
            "loc": 200,
            "coupling": 0.3
        },
        "layered": {
            "components": 6,
            "loc": 250,
            "coupling": 0.5
        },
        "event_driven": {
            "components": 7,
            "loc": 280,
            "coupling": 0.2
        }
    }
