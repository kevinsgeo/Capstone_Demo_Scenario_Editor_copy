import json
import os
from typing import Dict, Any, Optional
from pathlib import Path

class ScenarioConfig:
    """Loads and manages scenario configurations from JSON file."""
    
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            # Default to config/scenarios_config.json relative to this file
            current_dir = Path(__file__).parent.parent
            config_path = current_dir / "config" / "scenarios_config.json"
        
        self.config_path = Path(config_path)
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file: {e}")
    
    def get_scenarios(self) -> Dict[str, Dict[str, str]]:
        """Get available scenarios with names and descriptions."""
        return {
            k: {
                "name": v["name"], 
                "description": v["description"]
            } 
            for k, v in self._config["scenarios"].items()
        }
    
    def get_scenario_config(self, scenario_id: str) -> Dict[str, Any]:
        """Get complete configuration for a specific scenario."""
        if scenario_id not in self._config["scenarios"]:
            available = ", ".join(self._config["scenarios"].keys())
            raise ValueError(f"Scenario '{scenario_id}' not found. Available: {available}")
        
        config = self._config["scenarios"][scenario_id].copy()
        config['id'] = scenario_id  # Add ID for convenience
        return config
    
    def scenario_exists(self, scenario_id: str) -> bool:
        """Check if a scenario exists."""
        return scenario_id in self._config["scenarios"]

