"""Configuration management."""

import yaml
from pathlib import Path
from typing import Optional

from .models import Configuration, LogLevel


class ConfigManager:
    """Manager for system configuration."""
    
    DEFAULT_CONFIG_PATH = Path("config/default_config.yaml")
    
    @staticmethod
    def load_from_file(config_path: Optional[Path] = None) -> Configuration:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to config file, uses default if None
            
        Returns:
            Configuration object
            
        Raises:
            ValueError: If config file is invalid
            FileNotFoundError: If config file doesn't exist
        """
        if config_path is None:
            config_path = ConfigManager.DEFAULT_CONFIG_PATH
        
        if not config_path.exists():
            # Return default configuration
            return Configuration()
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if data is None:
                return Configuration()
            
            # Parse filter_levels if present
            filter_levels = None
            if 'filter_levels' in data:
                filter_levels = [LogLevel[level] for level in data['filter_levels']]
            
            return Configuration(
                log_rate=data.get('log_rate', 100),
                info_ratio=data.get('info_ratio', 0.7),
                warn_ratio=data.get('warn_ratio', 0.2),
                error_ratio=data.get('error_ratio', 0.1),
                filter_levels=filter_levels,
                output_format=data.get('output_format', 'json')
            )
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML format: {e}")
        except KeyError as e:
            raise ValueError(f"Invalid log level in filter_levels: {e}")
        except Exception as e:
            raise ValueError(f"Error loading configuration: {e}")
    
    @staticmethod
    def save_to_file(config: Configuration, config_path: Path) -> None:
        """
        Save configuration to YAML file.
        
        Args:
            config: Configuration object
            config_path: Path to save config file
        """
        # Ensure directory exists
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'log_rate': config.log_rate,
            'info_ratio': config.info_ratio,
            'warn_ratio': config.warn_ratio,
            'error_ratio': config.error_ratio,
            'filter_levels': [level.value for level in config.filter_levels] if config.filter_levels else None,
            'output_format': config.output_format
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False)
    
    @staticmethod
    def get_default() -> Configuration:
        """Get default configuration."""
        return Configuration()
