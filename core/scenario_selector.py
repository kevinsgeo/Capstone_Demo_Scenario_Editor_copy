import os
import sys
from typing import Optional

# Add current directory to path for local imports
current_dir = os.path.dirname(__file__)
sys.path.append(os.path.dirname(current_dir))

from core.config_loader import ScenarioConfig

def select_scenario(config_path: Optional[str] = None) -> str:
    """Interactive scenario selection interface."""
    config = ScenarioConfig(config_path)
    scenarios = config.get_scenarios()
    
    print("\n" + "="*60)
    print("MULTI-SCENARIO DEMO SYSTEM")
    print("="*60)
    print("\nAvailable Scenarios:")
    print("-" * 60)
    
    for scenario_id, info in scenarios.items():
        print(f"[{scenario_id}] {info['name']}")
        print(f"    {info['description']}")
        print()
    
    while True:
        choice = input("Select scenario number: ").strip()
        if config.scenario_exists(choice):
            selected_scenario = scenarios[choice]
            print(f"\n✓ Selected: [{choice}] {selected_scenario['name']}")
            print(f"  Description: {selected_scenario['description']}")
            print("-" * 60)
            return choice
        
        available = ", ".join(scenarios.keys())
        print(f"❌ Invalid choice '{choice}'. Please select from: {available}")

def get_scenario_config(scenario_id: str, config_path: Optional[str] = None) -> dict:
    """Get configuration for a specific scenario without interactive selection."""
    config = ScenarioConfig(config_path)
    return config.get_scenario_config(scenario_id)
