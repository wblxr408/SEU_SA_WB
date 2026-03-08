"""Main entry point for log analysis system."""

import argparse
from pathlib import Path

from src.common.config import ConfigManager
from src.pipe_filter.pipeline import PipeFilterAnalyzer
from src.layered.presentation import LayeredAnalyzer
from src.event_driven.components import EventDrivenAnalyzer


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Real-time Log Analysis System")
    parser.add_argument(
        "--architecture",
        "-a",
        choices=["pipe_filter", "layered", "event_driven"],
        default="pipe_filter",
        help="Architecture style to use"
    )
    parser.add_argument(
        "--config",
        "-c",
        type=Path,
        default=None,
        help="Path to configuration file"
    )
    parser.add_argument(
        "--log-count",
        "-n",
        type=int,
        default=100,
        help="Number of logs to process"
    )
    
    args = parser.parse_args()
    
    # Load configuration
    if args.config:
        config = ConfigManager.load_from_file(args.config)
    else:
        config = ConfigManager.get_default()
    
    print(f"Starting {args.architecture} architecture...")
    print(f"Processing {args.log_count} logs...")
    
    # Create analyzer
    if args.architecture == "pipe_filter":
        analyzer = PipeFilterAnalyzer(config)
    elif args.architecture == "layered":
        analyzer = LayeredAnalyzer(config)
    else:  # event_driven
        analyzer = EventDrivenAnalyzer(config)
    
    # Run analysis
    stats = analyzer.run(args.log_count)
    
    # Display results
    print("\n=== Statistics ===")
    print(f"INFO:  {stats.info_count}")
    print(f"WARN:  {stats.warn_count}")
    print(f"ERROR: {stats.error_count}")
    print(f"TOTAL: {stats.total_count}")
    print(f"Throughput: {stats.throughput:.2f} logs/sec")


if __name__ == "__main__":
    main()
