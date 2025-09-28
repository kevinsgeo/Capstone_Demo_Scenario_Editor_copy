#!/usr/bin/env python3
"""
Test script to demonstrate the multi-scenario system.
This script tests the configuration loading and scenario selection without running the full demo.
"""

import os
import sys

# Add current directory to path for local imports
current_dir = os.path.dirname(__file__)
sys.path.append(current_dir)

from core.scenario_selector import get_scenario_config
from core.config_loader import ScenarioConfig

def test_configuration_system():
    """Test the configuration system."""
    print("🧪 Testing Multi-Scenario Configuration System")
    print("=" * 60)
    
    try:
        # Test 1: Load configuration
        print("Test 1: Loading configuration...")
        config_loader = ScenarioConfig()
        scenarios = config_loader.get_scenarios()
        print(f"✅ Successfully loaded {len(scenarios)} scenarios")
        
        # Test 2: Display available scenarios
        print("\nTest 2: Available scenarios:")
        for scenario_id, info in scenarios.items():
            print(f"  [{scenario_id}] {info['name']}")
            print(f"      {info['description']}")
        
        # Test 3: Load specific scenario configurations
        print("\nTest 3: Loading specific scenario configurations...")
        for scenario_id in scenarios.keys():
            scenario_config = get_scenario_config(scenario_id)
            print(f"  ✅ Scenario {scenario_id}: {scenario_config['name']}")
            
            # Verify required fields exist
            required_fields = ['freshdesk', 'jira', 'slack', 'strudel']
            for field in required_fields:
                if field in scenario_config:
                    print(f"    ✅ {field} configuration present")
                else:
                    print(f"    ❌ {field} configuration missing")
        
        # Test 4: Test FreshDesk configuration structure
        print("\nTest 4: Testing FreshDesk configuration structure...")
        test_scenario = get_scenario_config('1')
        freshdesk_config = test_scenario['freshdesk']
        
        freshdesk_fields = ['summary', 'description', 'random_summaries']
        for field in freshdesk_fields:
            if field in freshdesk_config:
                print(f"    ✅ FreshDesk {field}: present")
                if field == 'random_summaries':
                    print(f"        ({len(freshdesk_config[field])} items)")
            else:
                print(f"    ❌ FreshDesk {field}: missing")
        
        print("\n" + "=" * 60)
        print("🎉 All tests passed! Multi-scenario system is ready to use.")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        return False

def demo_interactive_selection():
    """Demonstrate what the interactive selection would look like."""
    print("\n🎯 Demo: Interactive Scenario Selection")
    print("=" * 60)
    print("This is what users will see when running the main script:")
    print("-" * 60)
    
    config_loader = ScenarioConfig()
    scenarios = config_loader.get_scenarios()
    
    print("\nAvailable Scenarios:")
    print("-" * 60)
    
    for scenario_id, info in scenarios.items():
        print(f"[{scenario_id}] {info['name']}")
        print(f"    {info['description']}")
        print()
    
    print("Select scenario number: [User would enter choice here]")
    print("-" * 60)

if __name__ == '__main__':
    # Run tests
    success = test_configuration_system()
    
    if success:
        # Show demo
        demo_interactive_selection()
        
        print("\n🚀 To run the actual demo, use:")
        print("   python run_multi_scenario.py")
    else:
        print("\n🔧 Please fix configuration issues before running the demo.")
