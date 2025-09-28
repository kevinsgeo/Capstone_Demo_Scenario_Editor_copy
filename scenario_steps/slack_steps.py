import os
import sys
from datetime import datetime, timedelta
from accessors.slack_bot_client import SlackBotClient
from dotenv import load_dotenv

# Add parent directory to path for utils import
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from utils import _exit_demo

# Load environment - use dynamic path
current_dir = os.path.dirname(__file__)
env_file = os.path.join(current_dir, '..', '.env')
env_file = os.path.abspath(env_file)  # Resolve to absolute path

if not os.path.exists(env_file):
    raise FileNotFoundError(f"Environment file not found at {env_file}")
print(f"Loading environment file from {env_file}")
load_dotenv(dotenv_path=env_file)

def _send_message_with_blocks_to_channel(slack_client, channel, message, blocks):
    """Send message with blocks to Slack channel."""
    success = slack_client.send_message(channel, message, blocks=blocks)
    if success:
        print("Message delivered.")
    else:
        print("Failed to send message.")
    
def _generate_slack_message(jira_bug_url, jira_bug_id, fresh_desk_issue_url, scenario_config):
    """Generate Slack message using configuration data."""
    slack_message = input("Do you want to generate Slack message (y/n):")
    if slack_message.lower() == "y":
        slack_accessor = SlackBotClient(os.getenv("SLACK_BOT_TOKEN"))
        channel = 'C08TL1R62UX'
        assert channel is not None, "SLACK_CHANNEL_ID is not set"
        
        # Get message from config, with jira_bug_id replacement
        message_template = scenario_config['slack'].get('deployment_message', 'Bug {jira_bug_id} has been deployed to production.')
        message = message_template.format(jira_bug_id=jira_bug_id)
        
        blocks = _get_slack_blocks(jira_bug_url, jira_bug_id, fresh_desk_issue_url, scenario_config)
        slack_accessor.send_message(channel, message, blocks=blocks)
        print("Slack message generated")
        pass
    elif slack_message.lower() == "n":
        print(" *** No Slack message generated")
        _exit_demo(None)
    else:
        print(" *** Invalid input")
        _exit_demo(None)

def _get_slack_blocks(jira_bug_url, jira_bug_id, fresh_desk_issue_url, scenario_config):
    """Get Slack blocks based on scenario configuration."""
    now = datetime.now()
    current_time = now.strftime("%Y-%m-%d %H:%M:%S")
    four_minutes_ago = (now - timedelta(minutes=4)).strftime("%Y-%m-%d %H:%M:%S")
    
    scenario_id = scenario_config['id']
    scenario_name = scenario_config['name']

    # Check if scenario has custom Slack blocks configured
    if 'blocks' in scenario_config['slack']:
        # Use the configured blocks and do variable substitutions
        deployment_completed_blocks = []
        for block in scenario_config['slack']['blocks']:
            # Deep copy the block to avoid modifying the original config
            import copy
            processed_block = copy.deepcopy(block)
            
            # Process text substitutions in the block
            processed_block = _substitute_variables_in_block(
                processed_block, 
                {
                    'jira_bug_url': jira_bug_url,
                    'fresh_desk_issue_url': fresh_desk_issue_url,
                    'current_time': current_time,
                    'four_minutes_ago': four_minutes_ago
                }
            )
            deployment_completed_blocks.append(processed_block)
        
        return deployment_completed_blocks
    
    # Fallback to generic block structure for scenarios without custom blocks
    deployment_completed_blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"Deployment Completed: {scenario_name}",
                "emoji": True
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Scenario:* {scenario_name}\n*Description:* {scenario_config['description']}"
            }
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Scenario ID:*\n{scenario_id}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Environment:*\nprod"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Start Time:*\n{four_minutes_ago}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*End Time:*\n{current_time}"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Jira Bug:*\n<{jira_bug_url}|View Ticket>"
                },
                {
                    "type": "mrkdwn",
                    "text": f"*FreshDesk Issue:*\n<{fresh_desk_issue_url}|View Issue>"
                }
            ]
        },
        {
            "type": "divider"
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Summary:* The issue reported in scenario '{scenario_name}' has been resolved and deployed to production. All affected systems are now functioning normally."
            }
        }
    ]
    
    # For specific scenarios, add custom content (for scenarios without custom blocks)
    if scenario_id == "1":
        deployment_completed_blocks.extend([
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Customer Impact:* Price updates for the 'soft-cheese' widget are now working correctly. Customers can update prices normally and changes appear immediately in their stores."
                }
            }
        ])
    elif scenario_id == "2":
        deployment_completed_blocks.extend([
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Customer Impact:* Identity verification timeouts have been resolved. Customers can now complete account opening processes without intermittent failures."
                }
            }
        ])
    elif scenario_id == "3":
        deployment_completed_blocks.extend([
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Customer Impact:* Battery recall issue resolved through RMA process. Customer has been contacted for immediate battery replacement."
                }
            }
        ])
    
    return deployment_completed_blocks

def _substitute_variables_in_block(block, variables):
    """Recursively substitute variables in a Slack block structure."""
    if isinstance(block, dict):
        result = {}
        for key, value in block.items():
            result[key] = _substitute_variables_in_block(value, variables)
        return result
    elif isinstance(block, list):
        return [_substitute_variables_in_block(item, variables) for item in block]
    elif isinstance(block, str):
        # Replace variables in string format like {variable_name}
        result = block
        for var_name, var_value in variables.items():
            result = result.replace(f'{{{var_name}}}', str(var_value))
        return result
    else:
        return block
