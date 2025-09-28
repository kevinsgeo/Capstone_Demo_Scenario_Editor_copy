import os
import sys
import dotenv
from accessors.strudel_accessor import StrudelAccessor
from accessors.freshdesk_accessor import FreshdeskAccessor
from accessors.jira_accessor import JiraAccessor

# Add current directory to path for local imports
current_dir = os.path.dirname(__file__)
sys.path.append(current_dir)

# Import multi-scenario modules
from core.scenario_selector import select_scenario, get_scenario_config
from scenario_steps.freshdesk_steps import _generate_client_complain, _generate_random_domain_specific_issue, _generate_agent_response
from scenario_steps.strudel_steps import _generate_strudel_l1_response, _generate_strudel_open_bug_comment
from scenario_steps.jira_steps import _open_jira_bug, _open_jira_dev_sub_task, _close_jira_issues, _approve_jira_deployment_ticket
from scenario_steps.slack_steps import _generate_slack_message

def main_demo_script(admin_freshdesk_accessor, user_freshdesk_accessor, jira_accessor, scenario_config):
    """Main demo script that runs the selected scenario."""
    scenario_name = scenario_config['name']
    scenario_id = scenario_config['id']
    
    print(f"🚀 Demo loop started for scenario [{scenario_id}]: {scenario_name}")
    print("=" * 80)
    
    # Step 1: Generate random domain-specific issues (optional)
    _generate_random_domain_specific_issue(admin_freshdesk_accessor, scenario_config)
    
    # Step 2: Generate the main client complaint
    issue_id = _generate_client_complain(admin_freshdesk_accessor, scenario_config) 
    fresh_desk_issue_url = f"https://strudelbots.freshdesk.com/helpdesk/tickets/{issue_id}"
    print(f"📧 FreshDesk ticket created: {fresh_desk_issue_url}")
    
    # Step 3: Open Jira bug
    jira_bug_id = _open_jira_bug(issue_id, jira_accessor, fresh_desk_issue_url, scenario_config)
    jira_bug_url = f"https://customer-shtrudelbots.atlassian.net/browse/{jira_bug_id}"
    print(f"🐛 Jira bug created: {jira_bug_id}")
    print(f"🔗 Jira URL: {jira_bug_url}")
    
    # Step 4: Generate Strudel L1 response
    # Check if L1 response is configured for this scenario
    if 'strudel' in scenario_config and 'l1_response' in scenario_config['strudel'] and scenario_config['strudel']['l1_response'].strip():
        _generate_strudel_l1_response(admin_freshdesk_accessor, issue_id, scenario_config, jira_bug_url)
    else:
        print("⚠️  No Strudel L1 response configured for this scenario.")
        print("💡 You can add one using the WYSIWYG editor in the Strudel tab.")
        print("📝 Skipping L1 response generation...")
    
    # Optional steps (uncomment as needed)
    # _generate_agent_response(user_freshdesk_accessor, issue_id, scenario_config)
    # _generate_strudel_open_bug_comment(admin_freshdesk_accessor, issue_id, jira_bug_url, scenario_config)
    # dev_sub_tasks = _open_jira_dev_sub_task(jira_accessor, jira_bug_id, scenario_config)
    # _close_jira_issues(jira_accessor, [dev_sub_tasks[0], dev_sub_tasks[1]])
    # _approve_jira_deployment_ticket(jira_accessor, dev_sub_tasks[2])
    
    # Step 5: Generate Slack message
    _generate_slack_message(jira_bug_url, jira_bug_id, fresh_desk_issue_url, scenario_config)
    
    print("=" * 80)
    print(f"✅ Demo completed successfully for scenario [{scenario_id}]: {scenario_name}")
    print("=" * 80)

def _set_up_env():
    """Set up environment variables."""
    # Use dynamic path to find .env file
    current_dir = os.path.dirname(__file__)
    env_file = os.path.join(current_dir, '.env')
    env_file = os.path.abspath(env_file)  # Resolve to absolute path
    
    if not os.path.exists(env_file):
        raise FileNotFoundError(f"Environment file not found at {env_file}")
    
    print(f"📄 Loading environment from: {env_file}")
    dotenv.load_dotenv(env_file)
    
    # Validate required environment variables
    ADMIN_FRESH_DESK_PROJECT_KEY = os.environ.get("STRUDEL_ADMIN_FRESH_DESK_API_KEY")
    USER_FRESH_DESK_PROJECT_KEY = os.environ.get("STRUDEL_USER_FRESH_DESK_API_KEY")
    BASE_URL = os.environ.get("FRESH_DESK_DOMAIN")
    
    if not ADMIN_FRESH_DESK_PROJECT_KEY:
        raise ValueError("❌ STRUDEL_ADMIN_FRESH_DESK_API_KEY is not set")
    if not USER_FRESH_DESK_PROJECT_KEY:
        raise ValueError("❌ STRUDEL_USER_FRESH_DESK_API_KEY is not set")
    if not BASE_URL:
        raise ValueError("❌ FRESH_DESK_DOMAIN is not set")
    
    print("✅ Environment variables loaded successfully")
    return ADMIN_FRESH_DESK_PROJECT_KEY, USER_FRESH_DESK_PROJECT_KEY, BASE_URL

def display_welcome():
    """Display welcome message and system info."""
    print("\n" + "="*80)
    print("🎯 MULTI-SCENARIO DEMO SYSTEM")
    print("="*80)
    print("📁 Configuration-driven demo system")
    print("🔧 Modular and extensible architecture") 
    print("⚡ Easy scenario management via JSON config")
    print("="*80)

if __name__ == '__main__':
    try:
        # Display welcome message
        display_welcome()
        
        # Interactive scenario selection
        scenario_id = select_scenario()
        scenario_config = get_scenario_config(scenario_id)
        
        print(f"\n🎬 Initializing demo for: {scenario_config['name']}")
        print(f"📝 Description: {scenario_config['description']}")
        print("-" * 80)
        
        # Set up environment and accessors
        print("🔑 Setting up environment and API accessors...")
        ADMIN_FRESH_DESK_PROJECT_KEY, USER_FRESH_DESK_PROJECT_KEY, BASE_URL = _set_up_env()
        
        # Initialize FreshDesk accessors
        admin_fd_accessor = FreshdeskAccessor('Freshdesk', ADMIN_FRESH_DESK_PROJECT_KEY, BASE_URL)
        user_fd_accessor = FreshdeskAccessor('Freshdesk', USER_FRESH_DESK_PROJECT_KEY, BASE_URL)
        print("✅ FreshDesk accessors initialized")
        
        # Initialize Jira accessor
        JIRA_STRUDEL = os.environ.get("JIRA_STRUDEL_SCENARIO_1")
        JIRA_EMAIL = os.environ.get("JIRA_EMAIL")
        jira_url = "https://customer-shtrudelbots.atlassian.net"
        jira = JiraAccessor(jira_url, JIRA_EMAIL, JIRA_STRUDEL)
        print("✅ Jira accessor initialized")
        
        print("-" * 80)
        
        # Run the demo
        main_demo_script(admin_fd_accessor, user_fd_accessor, jira, scenario_config)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user")
        print("👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error occurred during demo execution:")
        print(f"   {str(e)}")
        print("\n🔍 Please check your configuration and try again.")
        raise
