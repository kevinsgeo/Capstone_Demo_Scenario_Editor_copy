from utils import _exit_demo
import random

def _generate_fresh_desk_issue(freshdesk_accessor, scenario_config):
    """Generate a FreshDesk issue using configuration data."""
    summary = _get_summary(scenario_config)
    description = _get_description(scenario_config)
    project_key = "TEST"
    issue_type = "Support"
    issue_id = freshdesk_accessor.create_issue(project_key, summary, description, issue_type)    
    return issue_id

def _generate_random_domain_specific_issue(freshdesk_accessor, scenario_config):
    """Generate random domain-specific issues using configuration data."""
    summaries = input("Do you want to generate RANDOM domain specific issue (y/n):")
    if summaries.lower() == "y":
        print("Generating random domain specific issue")
        summaries = _get_random_domain_specific_summaries(scenario_config)
        descriptions = ["test description"] * len(summaries)
        for summary, description in zip(summaries, descriptions):   
            project_key = "TEST"
            issue_type = "Support"
            issue_id = freshdesk_accessor.create_issue(project_key, summary, description, issue_type)    
            print(f"Created issue: {issue_id}.")
    elif summaries.lower() == "n":
        print("No new issue created")
        return
    else:
        print("Invalid input")
        _exit_demo(None)

def _get_summary(scenario_config):
    """Get summary from scenario configuration."""
    return scenario_config['freshdesk']['summary']

def _get_random_domain_specific_summaries(scenario_config):
    """Get random summaries from scenario configuration."""
    summaries = scenario_config['freshdesk']['random_summaries']
    # Return a random sample of 7 summaries, or all if less than 7
    sample_size = min(7, len(summaries))
    return random.sample(summaries, sample_size)

def _generate_agent_response(freshdesk_accessor, issue_id, scenario_config):
    """Generate agent response using configuration data."""
    new_comment = input("Do you want to generate new human agent response (y/n):")
    agent_response = _get_agent_response(scenario_config)
    if new_comment.lower() == "y":  
        freshdesk_accessor.add_comment(issue_id, agent_response)  
    elif new_comment.lower() == "n":
        print("No new comment generated")
    else:
        print("Invalid input")
        _exit_demo(None)

def _get_agent_response(scenario_config):
    """Get agent response from scenario configuration."""
    return scenario_config['freshdesk'].get('agent_response', '')

def _generate_client_complain(freshdesk_accessor, scenario_config):
    """Generate client complaint using configuration data."""
    new_issue = input("Do you want to generate new support case (y/n):")
    if new_issue.lower() == "y":
        issue_details = _generate_fresh_desk_issue(freshdesk_accessor, scenario_config)
        return issue_details
    elif new_issue.lower() == "n":
        print(" *** No new issue created")
        _exit_demo(None)
    else:
        print(" *** Invalid input")
        _exit_demo(None)

def _get_description(scenario_config):
    """Get description from scenario configuration."""
    description = scenario_config['freshdesk']['description']
    return _fix_freshdesk_html_formatting(description)

def _fix_freshdesk_html_formatting(html_content):
    """
    Fix HTML formatting for Freshdesk API compatibility.
    
    Conservative approach: Only fix specific problematic <br> patterns
    that are known to cause display issues with the Freshdesk API.
    
    Based on Freshdesk API documentation and community feedback:
    - Convert signature line breaks (Thanks,<br>Name<br>) to separate <p> tags
    - Preserve other <br> tags that work fine with the API
    """
    import re
    
    if not html_content or '<br>' not in html_content:
        return html_content
    
    # Only fix specific problematic patterns:
    
    # Pattern 1: Thanks,<br>\n    Name<br> (common signature pattern)
    html_content = re.sub(
        r'Thanks,<br>\s*\n\s*([^<]+)<br>',
        r'Thanks,</p>\n    <p>\1',
        html_content
    )
    
    # Pattern 2: Name<br>\n    Company<br>\n    Email<br> (contact info pattern)
    html_content = re.sub(
        r'([^<>\n]+)<br>\s*\n\s*([^<>\n]+)<br>\s*\n\s*([^<>\n]+)<br>',
        r'\1</p>\n    <p>\2</p>\n    <p>\3',
        html_content
    )
    
    return html_content
