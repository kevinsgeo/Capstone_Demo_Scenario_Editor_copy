import os
from utils import _exit_demo

def _open_jira_dev_sub_task(jira_accessor, jira_bug_id, scenario_config):
    """Create Jira development sub-tasks using configuration data."""
    dev_ticket = input("Do you want to generate Jira dev ticket (y/n):")
    
    if dev_ticket.lower() == "y":
        return _generate_sub_tasks(jira_accessor, jira_bug_id, scenario_config)
    elif dev_ticket.lower() == "n":
        print("No Jira dev task generated")
        _exit_demo
    else:
        print("Invalid input")
        _exit_demo(None)

def _generate_sub_tasks(jira_accessor, jira_bug_id, scenario_config):
    """Generate sub-tasks based on scenario configuration."""
    sub_task_config = scenario_config['jira']['sub_tasks']
    title = sub_task_config['title']
    
    scenario_id = scenario_config['id']
    
    if scenario_id == "1":
        task_id1 = jira_accessor.create_issue('DEV', title, 'implement pricing redirection', 'Sub-task', parent_issue_key=jira_bug_id)
        task_id2 = jira_accessor.create_issue('DEV', "Integration test for pricing redirection", "", 'Sub-task', 
                                            parent_issue_key=jira_bug_id)
        task_id3 = jira_accessor.create_issue('DEV', "Deployment approval", "", 'Sub-task', parent_issue_key=jira_bug_id)
        return [task_id1, task_id2, task_id3]
    elif scenario_id == "2":
        task_id1 = jira_accessor.create_issue('DEV', "Fix identity verification issue", _get_sub_task_description(scenario_config), 'Sub-task', 
                                            adf=True, parent_issue_key=jira_bug_id)
        task_id2 = jira_accessor.create_issue('DEV', "Integration test for identity verification issue", "", 'Sub-task', 
                                            parent_issue_key=jira_bug_id)
        task_id3 = jira_accessor.create_issue('DEV', "Deployment approval", "", 'Sub-task', parent_issue_key=jira_bug_id)
        return [task_id1, task_id2, task_id3]
    elif scenario_id == "3":
        task_id1 = jira_accessor.create_issue('DEV', "Fix LiDAR sensor frequency reduction in low battery mode", _get_sub_task_description(scenario_config), 'Sub-task', 
                                            adf=True, parent_issue_key=jira_bug_id)
        task_id2 = jira_accessor.create_issue('DEV', "Integration test for LiDAR sensor frequency reduction in low battery mode", "", 'Sub-task', 
                                            parent_issue_key=jira_bug_id)
        task_id3 = jira_accessor.create_issue('DEV', "Deployment approval", "", 'Sub-task', parent_issue_key=jira_bug_id)
        return [task_id1, task_id2, task_id3]
    elif scenario_id == "5":
        # Scenario 5 doesn't create sub-tasks in the original implementation
        print("Scenario 5 does not create Jira sub-tasks")
        return []
    else:
        raise ValueError(f"Invalid scenario number: {scenario_id}")

def _get_sub_task_description(scenario_config):
    """Get sub-task description for scenarios that need ADF format."""
    # For scenario 3, return the hardcoded ADF format description
    # This could be moved to config later if needed
    return {
      "version": 1,
      "type": "doc",
      "content": [
        {
          "type": "paragraph",
          "content": [
            { "type": "text", "text": "Confirm and address the LiDAR sensor frequency reduction that occurs in low battery mode. Current behavior reduces the scan rate from 30Hz to 12Hz, creating perception gaps (~340ms) that can lead to collisions during high-demand modes like Active Track." }
          ]
        },
        {
          "type": "heading",
          "attrs": { "level": 2 },
          "content": [{ "type": "text", "text": "Scope" }]
        },
        {
          "type": "bulletList",
          "content": [
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Confirm the logic controlling LiDAR scan rate during low battery conditions." }] }] },
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Ensure minimum safe LiDAR frequency is maintained in Active Track and similar modes." }] }] },
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Propose adjustments to battery management or sensor prioritization to prevent critical perception loss." }] }] },
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Validate changes through testing to ensure no adverse impact on system stability." }] }] }
          ]
        },
        {
          "type": "heading",
          "attrs": { "level": 2 },
          "content": [{ "type": "text", "text": "Acceptance Criteria" }]
        },
        {
          "type": "bulletList",
          "content": [
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Minimum LiDAR frequency is preserved in Active Track, even in low battery." }] }] },
            { "type": "listItem", "content": [{ "type": "paragraph", "content": [{ "type": "text", "text": "Any firmware/configuration updates are tested and documented." }] }] }
          ]
        }
      ]
    }

def _open_jira_bug(client_ticket_id, jira_accessor, fresh_desk_issue_url, scenario_config):
    """Create a Jira bug using configuration data."""
    open_bug = input(f"Do you want to open Jira bug for client ticket {client_ticket_id} (y/n):")
    description = _get_bug_description(fresh_desk_issue_url, scenario_config)
    title = _get_title(scenario_config)
    
    if open_bug.lower() == "y":
        bug_id = jira_accessor.create_issue('DEV', title, description, 'Bug', adf=True)
        print("Jira bug opened")
        return bug_id
    elif open_bug.lower() == "n":
        print(" *** No Jira bug closed")
        _exit_demo(None)

def _get_title(scenario_config):
    """Get Jira bug title from scenario configuration."""
    return scenario_config['jira']['title']

def _get_bug_description(fresh_desk_issue_url, scenario_config):
    """Get Jira bug description from scenario configuration."""
    scenario_id = scenario_config['id']
    
    # Check if the scenario has a custom description in config
    if 'description' in scenario_config['jira'] and scenario_config['jira']['description']:
        # Use the configured description (deep copy to avoid modifying original)
        import copy
        description = copy.deepcopy(scenario_config['jira']['description'])
        
        # Sanitize ADF content to prevent 4-byte Unicode issues (JRASERVER-44069)
        from editor.utils.adf_converter import sanitize_adf_for_jira
        description = sanitize_adf_for_jira(description)
        
        # Add the Freshdesk link at the end if it's not already there
        freshdesk_link_content = {
            "type": "paragraph",
            "content": [
                { "type": "text", "text": "Visit " },
                {
                    "type": "text",
                    "text": "Freshdesk Ticket",
                    "marks": [
                        {
                            "type": "link",
                            "attrs": {
                                "href": fresh_desk_issue_url
                            }
                        }
                    ]
                },
                { "type": "text", "text": " for more info." }
            ]
        }
        
        # Add the link to the end of the content
        description['content'].append(freshdesk_link_content)
        return description
    else:
        # Fallback to simple description
        base_description = {
            "version": 1,
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        { "type": "text", "text": f"Issue reported for scenario {scenario_id}: {scenario_config['name']}" }
                    ]
                },
                {
                    "type": "paragraph",
                    "content": [
                        { "type": "text", "text": "Visit " },
                        {
                            "type": "text",
                            "text": "Freshdesk Ticket",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {
                                        "href": fresh_desk_issue_url
                                    }
                                }
                            ]
                        },
                        { "type": "text", "text": " for more info." }
                    ]
                }
            ]
        }
        
        return base_description

def _close_jira_issues(jira_accessor, issues:list):
    """Close Jira issues."""
    close_issues = input("Do you want to close Jira issues (y/n):")
    if close_issues.lower() == "y":
        transitions = jira_accessor.get_issue_transitions(issues[1])
        for issue in issues:
            print(f'Transition for {issue}: 5')
            jira_accessor.transition_issue(issue, 5)
        print("Jira issues closed")
        pass
    elif close_issues.lower() == "n":
        print(" *** No Jira issues closed")
        _exit_demo(None)

def _approve_jira_deployment_ticket(jira_accessor, dev_sub_task_id):
    """Approve Jira deployment ticket."""
    deployment_ticket = input("Do you want to approve Jira deployment ticket (y/n):")
    if deployment_ticket.lower() == "y":
        jira_accessor.add_comment(dev_sub_task_id, "Deployment ticket approved")
        print("Jira deployment ticket approved")
        pass
    elif deployment_ticket.lower() == "n":
        print("No Jira deployment ticket approved")
        _exit_demo(None)
