# Multi-Scenario Demo System

A modular, configuration-driven demo system that allows you to easily manage and run different support bot scenarios without modifying code.

## 🎯 Features

- **Configuration-Driven**: All scenario content stored in JSON configuration
- **Interactive Selection**: User-friendly scenario picker
- **Modular Architecture**: Clean separation of concerns
- **Easy Extension**: Add new scenarios by just editing JSON
- **Backward Compatible**: Preserves all existing functionality

## 📁 Directory Structure

```
multi_scenario/
├── README.md                          # This file
├── run_multi_scenario.py              # Main runner script
├── test_selector.py                   # Test/demo script
├── utils.py                           # Utility functions
├── config/
│   ├── __init__.py
│   └── scenarios_config.json          # All scenario configurations
├── core/
│   ├── __init__.py
│   ├── config_loader.py               # Configuration management
│   └── scenario_selector.py           # Interactive selection
├── scenario_steps/
│   ├── __init__.py
│   ├── freshdesk_steps.py             # FreshDesk operations
│   ├── jira_steps.py                  # Jira operations
│   ├── slack_steps.py                 # Slack operations
│   └── strudel_steps.py               # Strudel AI operations
└── assets/
    ├── __init__.py
    ├── drone_battery_30hz_20250714_131636.png
    └── drone_battery_30hz_20250714_131726.png
```

## 🚀 Quick Start

### 1. Test the System
```bash
cd experiments/demo_scripts/multi_scenario
python test_selector.py
```

### 2. Run Interactive Demo
```bash
python run_multi_scenario.py
```

### 3. Select Your Scenario
The system will display available scenarios:
```
============================================================
MULTI-SCENARIO DEMO SYSTEM
============================================================

Available Scenarios:
------------------------------------------------------------
[1] Cheese Platform - Price Updates
    E-commerce pricing widget failure scenario for cheese marketplace

[2] Banking Platform - Identity Verification
    Financial services identity verification timeout scenario

[3] Drone Platform - Battery Emergency
    Drone battery critical alert and emergency landing scenario

[5] Banking Platform - PDF Generation
    Financial services PDF generation concurrency failure scenario

Select scenario number: 
```

## 📋 Available Scenarios

### Scenario 1: Cheese Platform - Price Updates
- **Domain**: E-commerce marketplace
- **Issue**: Price update widget failure
- **Components**: FreshDesk ticket, Jira bug, Slack notification
- **Complexity**: Medium

### Scenario 2: Banking Platform - Identity Verification  
- **Domain**: Financial services
- **Issue**: Identity verification timeouts
- **Components**: Customer complaint, engineering investigation, deployment
- **Complexity**: High

### Scenario 3: Drone Platform - Battery Emergency
- **Domain**: Drone operations
- **Issue**: Battery critical alert and emergency landing
- **Components**: Safety incident, RMA process, customer communication
- **Complexity**: Medium

### Scenario 5: Banking Platform - PDF Generation
- **Domain**: Financial services
- **Issue**: PDF generation concurrency failures
- **Components**: Batch processing issue, engineering fix, customer notification
- **Complexity**: High

## 🔧 Configuration Management

### Adding a New Scenario

1. **Edit `config/scenarios_config.json`**:
```json
{
  "scenarios": {
    "6": {
      "name": "Your New Scenario",
      "description": "Description of what this scenario demonstrates",
      "freshdesk": {
        "summary": "Issue summary",
        "description": "HTML description",
        "random_summaries": ["List", "of", "related", "issues"]
      },
      "jira": {
        "title": "Jira bug title"
      },
      "slack": {
        "deployment_message": "Deployment message template"
      },
      "strudel": {
        "l1_response_template": "response_template_name"
      }
    }
  }
}
```

2. **No code changes required!** The system will automatically:
   - Detect the new scenario
   - Display it in the selection menu
   - Use the configuration data for all operations

### Modifying Existing Scenarios

Simply edit the corresponding section in `scenarios_config.json`. Changes take effect immediately.

## 🔄 Migration from scenario_2_Financial

The new multi-scenario system **preserves all functionality** from the original `scenario_2_Financial` folder while adding:

- Configuration-driven content management
- Interactive scenario selection
- Modular architecture
- Easy extensibility

### Key Differences:
- **Before**: Hardcoded scenario number (`scenario_number = 5`)
- **After**: Interactive selection from available scenarios
- **Before**: Content scattered across multiple files
- **After**: All content centralized in JSON configuration
- **Before**: Adding scenarios required code changes
- **After**: Adding scenarios only requires JSON edits

## 🧪 Testing

### Run All Tests
```bash
python test_selector.py
```

### Test Specific Components
```python
# Test configuration loading
from core.config_loader import ScenarioConfig
config = ScenarioConfig()
scenarios = config.get_scenarios()

# Test scenario selection
from core.scenario_selector import get_scenario_config
scenario = get_scenario_config('1')
```

## 🛠️ Environment Setup

The system uses the same environment configuration as the original:
- Environment file: `experiments/demo_scripts/accessors/.env`
- Required variables:
  - `STRUDEL_ADMIN_FRESH_DESK_API_KEY`
  - `STRUDEL_USER_FRESH_DESK_API_KEY`
  - `FRESH_DESK_DOMAIN`
  - `JIRA_STRUDEL_SCENARIO_1`
  - `JIRA_EMAIL`
  - `SLACK_BOT_TOKEN`

## 📝 Demo Flow

1. **Welcome & Selection**: Interactive scenario picker
2. **Environment Setup**: API accessor initialization
3. **FreshDesk Operations**: Create tickets and comments
4. **Jira Integration**: Create bugs and sub-tasks
5. **Strudel AI**: Generate automated responses
6. **Slack Notifications**: Send deployment messages
7. **Completion**: Summary and cleanup

## 🔍 Troubleshooting

### Configuration Issues
- Verify `scenarios_config.json` is valid JSON
- Check all required fields are present for each scenario
- Run `python test_selector.py` to validate configuration

### Environment Issues
- Ensure `.env` file exists and contains all required variables
- Verify API credentials are valid and have necessary permissions

### Import Issues
- Make sure you're running from the `multi_scenario` directory
- Check that all `__init__.py` files are present

## 🎨 Customization

### Slack Messages
Edit the `_get_slack_blocks()` function in `scenario_steps/slack_steps.py` to customize Slack message formatting.

### Strudel Responses
L1 responses are currently hardcoded in `scenario_steps/strudel_steps.py` but can be moved to configuration if needed.

### Adding New Step Types
Create new functions in the appropriate `scenario_steps/*.py` files and call them from `run_multi_scenario.py`.

## 📚 Next Steps

1. **Full Slack Integration**: Move complete Slack block configurations to JSON
2. **Response Templates**: Move Strudel L1 responses to configuration
3. **Validation**: Add JSON schema validation for configurations
4. **Web Interface**: Create web-based scenario selection and management
5. **Analytics**: Add logging and metrics for demo usage

---

**Note**: This system maintains 100% compatibility with the original `scenario_2_Financial` functionality while providing a modern, extensible architecture for demo management.

