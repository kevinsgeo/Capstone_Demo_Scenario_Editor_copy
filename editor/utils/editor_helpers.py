"""
Editor helper functions for loading, saving, and managing scenario data.
"""
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add parent directory to path to import from core
parent_dir = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.append(parent_dir)
from core.config_loader import ScenarioConfig

class EditorConfigManager:
    """Manages scenario configuration for the editor."""
    
    def __init__(self, config_path: str = None):
        if config_path is None:
            # Build path relative to this file's location
            config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config', 'scenarios_config.json')
        self.config_path = Path(config_path)
        self.config = None
        self.load_config()
    
    def load_config(self) -> bool:
        """Load scenario configuration from JSON file."""
        try:
            print(f"DEBUG: Looking for config at: {self.config_path.absolute()}")
            if not self.config_path.exists():
                print(f"DEBUG: Config file does not exist at {self.config_path.absolute()}")
                # Create empty config if it doesn't exist
                self.config = {"scenarios": {}}
                self.save_config()
                return True
                
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            print(f"DEBUG: Successfully loaded {len(self.config.get('scenarios', {}))} scenarios")
            return True
        except Exception as e:
            print(f"Error loading config: {e}")
            self.config = {"scenarios": {}}
            return False
    
    def save_config(self) -> bool:
        """Save current configuration to JSON file."""
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get_scenarios(self) -> Dict[str, Dict]:
        """Get all scenarios."""
        return self.config.get('scenarios', {})
    
    def get_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Get a specific scenario by ID."""
        return self.config.get('scenarios', {}).get(scenario_id)
    
    def save_scenario(self, scenario_id: str, scenario_data: Dict) -> bool:
        """Save a scenario to the configuration."""
        try:
            if 'scenarios' not in self.config:
                self.config['scenarios'] = {}
            
            self.config['scenarios'][scenario_id] = scenario_data
            return self.save_config()
        except Exception as e:
            print(f"Error saving scenario {scenario_id}: {e}")
            return False
    
    def delete_scenario(self, scenario_id: str) -> bool:
        """Delete a scenario from the configuration."""
        try:
            if scenario_id in self.config.get('scenarios', {}):
                del self.config['scenarios'][scenario_id]
                return self.save_config()
            return False
        except Exception as e:
            print(f"Error deleting scenario {scenario_id}: {e}")
            return False
    
    def create_new_scenario(self, scenario_id: str, name: str, description: str) -> Dict:
        """Create a new scenario with basic structure."""
        new_scenario = {
            "id": scenario_id,
            "name": name,
            "description": description,
            "freshdesk": {
                "summary": "",
                "description": "",
                "random_summaries": [],
                "agent_response": ""
            },
            "jira": {
                "title": "",
                "description": "",
                "sub_tasks": {
                    "title": "",
                    "description": "",
                    "creates_subtasks": True,
                    "tasks": []
                }
            },
            "slack": {
                "deployment_message": "Bug {jira_bug_id} has been deployed to production."
            },
            "strudel": {
                "l1_response_template": f"scenario_{scenario_id}_l1_response"
            }
        }
        return new_scenario

def substitute_variables(content: str, variables: Dict[str, str]) -> str:
    """Substitute variables in content string."""
    result = content
    for var_name, var_value in variables.items():
        result = result.replace(f'{{{var_name}}}', str(var_value))
    return result

def validate_scenario(scenario_data: Dict) -> List[str]:
    """Validate scenario data and return list of errors."""
    errors = []
    
    # Check required fields
    required_fields = ['name', 'description', 'freshdesk', 'jira', 'slack', 'strudel']
    for field in required_fields:
        if field not in scenario_data:
            errors.append(f"Missing required field: {field}")
    
    # Check FreshDesk structure
    if 'freshdesk' in scenario_data:
        fd = scenario_data['freshdesk']
        if not fd.get('summary'):
            errors.append("FreshDesk summary is required")
        if not fd.get('description'):
            errors.append("FreshDesk description is required")
    
    # Check Jira structure
    if 'jira' in scenario_data:
        jira = scenario_data['jira']
        if not jira.get('title'):
            errors.append("Jira title is required")
    
    return errors

def get_preview_variables() -> Dict[str, str]:
    """Get sample variables for preview mode."""
    from datetime import datetime, timedelta
    
    now = datetime.now()
    four_minutes_ago = now - timedelta(minutes=4)
    
    return {
        'jira_bug_url': 'https://company.atlassian.net/browse/BUG-123',
        'jira_bug_id': 'BUG-123',
        'fresh_desk_issue_url': 'https://company.freshdesk.com/helpdesk/tickets/12345',
        'current_time': now.strftime("%Y-%m-%d %H:%M:%S"),
        'four_minutes_ago': four_minutes_ago.strftime("%Y-%m-%d %H:%M:%S")
    }
