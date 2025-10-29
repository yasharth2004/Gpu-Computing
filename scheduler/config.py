"""Configuration management for GPU Job Scheduler."""
import os
import json
from typing import Dict, Any, Optional
from pathlib import Path


class Config:
    """Configuration class for GPU Job Scheduler."""
    
    # Default configuration
    DEFAULT_CONFIG = {
        # Scheduler settings
        "scheduler": {
            "default_policy": "fifo",
            "scheduling_interval": 1.0,  # seconds
            "max_jobs_per_user": 10,
            "enable_preemption": True,
            "checkpoint_interval": 300,  # seconds (5 minutes)
        },
        
        # GPU settings
        "gpu": {
            "monitor_interval": 1.0,  # seconds
            "memory_threshold": 0.9,  # 90% memory usage threshold
            "utilization_threshold": 0.85,  # 85% utilization threshold
            "temperature_threshold": 80,  # Celsius
        },
        
        # Job settings
        "jobs": {
            "default_priority": 5,
            "min_priority": 1,
            "max_priority": 10,
            "default_gpu_count": 1,
            "max_gpu_count": 8,
            "default_timeout": 86400,  # 24 hours
        },
        
        # Storage settings
        "storage": {
            "database_path": "scheduler.db",
            "checkpoint_dir": "checkpoints",
            "log_dir": "logs",
            "metrics_retention_days": 30,
        },
        
        # Web dashboard settings
        "web": {
            "host": "0.0.0.0",
            "port": 5000,
            "debug": False,
            "secret_key": "change-this-in-production",
        },
        
        # CLI settings
        "cli": {
            "output_format": "table",  # table, json, yaml
            "color_output": True,
        },
    }
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize configuration.
        
        Args:
            config_file: Path to JSON configuration file
        """
        self.config: Dict[str, Any] = self.DEFAULT_CONFIG.copy()
        
        # Load from file if provided
        if config_file and os.path.exists(config_file):
            self.load_from_file(config_file)
        
        # Override with environment variables
        self._load_from_env()
        
        # Create necessary directories
        self._create_directories()
    
    def load_from_file(self, config_file: str) -> None:
        """Load configuration from JSON file.
        
        Args:
            config_file: Path to JSON configuration file
        """
        with open(config_file, 'r') as f:
            user_config = json.load(f)
            self._deep_update(self.config, user_config)
    
    def save_to_file(self, config_file: str) -> None:
        """Save configuration to JSON file.
        
        Args:
            config_file: Path to JSON configuration file
        """
        with open(config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def _load_from_env(self) -> None:
        """Load configuration from environment variables."""
        # Example: GPU_SCHEDULER_DB_PATH
        env_mappings = {
            'GPU_SCHEDULER_DB_PATH': ('storage', 'database_path'),
            'GPU_SCHEDULER_PORT': ('web', 'port'),
            'GPU_SCHEDULER_HOST': ('web', 'host'),
            'GPU_SCHEDULER_POLICY': ('scheduler', 'default_policy'),
        }
        
        for env_var, (section, key) in env_mappings.items():
            value = os.getenv(env_var)
            if value:
                if isinstance(self.config[section][key], int):
                    value = int(value)
                elif isinstance(self.config[section][key], float):
                    value = float(value)
                elif isinstance(self.config[section][key], bool):
                    value = value.lower() in ('true', '1', 'yes')
                self.config[section][key] = value
    
    def _create_directories(self) -> None:
        """Create necessary directories."""
        dirs_to_create = [
            self.config['storage']['checkpoint_dir'],
            self.config['storage']['log_dir'],
        ]
        
        for directory in dirs_to_create:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _deep_update(self, base: Dict, update: Dict) -> None:
        """Deep update nested dictionary.
        
        Args:
            base: Base dictionary to update
            update: Dictionary with updates
        """
        for key, value in update.items():
            if isinstance(value, dict) and key in base and isinstance(base[key], dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value
    
    def get(self, section: str, key: str, default: Any = None) -> Any:
        """Get configuration value.
        
        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Configuration value
        """
        return self.config.get(section, {}).get(key, default)
    
    def set(self, section: str, key: str, value: Any) -> None:
        """Set configuration value.
        
        Args:
            section: Configuration section
            key: Configuration key
            value: Value to set
        """
        if section not in self.config:
            self.config[section] = {}
        self.config[section][key] = value
    
    def __repr__(self) -> str:
        """String representation."""
        return f"Config({json.dumps(self.config, indent=2)})"


# Global config instance
config = Config()
