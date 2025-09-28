"""
Template system for common scenario content types.
"""
import json
from typing import Dict, List, Any

# Jira templates
JIRA_TEMPLATES = {
    "simple_bug": {
        "title": "Bug Report - [Component] Issue Description",
        "description": {
            "version": 1,
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Brief description of the issue."}
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Steps to Reproduce"}]
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [{
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Step 1"}]
                            }]
                        },
                        {
                            "type": "listItem",
                            "content": [{
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Step 2"}]
                            }]
                        }
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Expected vs Actual"}]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Expected: ", "marks": [{"type": "strong"}]},
                        {"type": "text", "text": "What should happen"}
                    ]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Actual: ", "marks": [{"type": "strong"}]},
                        {"type": "text", "text": "What actually happens"}
                    ]
                }
            ]
        },
        "sub_tasks": {
            "creates_subtasks": True,
            "title": "Bug Fix Implementation",
            "description": "Fix the reported issue",
            "tasks": [
                {"title": "Investigate root cause", "description": ""},
                {"title": "Implement fix", "description": ""},
                {"title": "Test fix", "description": ""},
                {"title": "Deploy to production", "description": ""}
            ]
        }
    },
    
    "feature_request": {
        "title": "Feature Request - [Feature Name]",
        "description": {
            "version": 1,
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Feature Description", "marks": [{"type": "strong"}]}
                    ]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Describe what the feature should do."}
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Business Value"}]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Explain why this feature is needed and what value it provides."}
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Acceptance Criteria"}]
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [{
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Criterion 1"}]
                            }]
                        },
                        {
                            "type": "listItem",
                            "content": [{
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "Criterion 2"}]
                            }]
                        }
                    ]
                }
            ]
        },
        "sub_tasks": {
            "creates_subtasks": True,
            "title": "Feature Implementation",
            "description": "Implement the requested feature",
            "tasks": [
                {"title": "Design feature architecture", "description": ""},
                {"title": "Implement core functionality", "description": ""},
                {"title": "Add tests", "description": ""},
                {"title": "Update documentation", "description": ""}
            ]
        }
    },
    
    "complex_investigation": {
        "title": "Investigation - [Issue Type] Analysis",
        "description": {
            "version": 1,
            "type": "doc",
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Issue summary and hypothesis."}
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Affected Systems"}]
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [{
                                "type": "paragraph",
                                "content": [{"type": "text", "text": "System 1 - impact description"}]
                            }]
                        }
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Investigation Findings"}]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Key findings from investigation."}
                    ]
                },
                {"type": "rule"},
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Proposed Solution"}]
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "Recommended approach to resolve the issue."}
                    ]
                }
            ]
        },
        "sub_tasks": {
            "creates_subtasks": False,
            "title": "",
            "description": "",
            "tasks": []
        }
    }
}

# Slack templates
SLACK_TEMPLATES = {
    "simple_deployment": {
        "deployment_message": "Bug {jira_bug_id} has been deployed to production."
    },
    
    "detailed_deployment": {
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": ":computer: *Deployment Completed* :white_check_mark:"
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": "*Environment:*\nprod"
                    },
                    {
                        "type": "mrkdwn",
                        "text": "*Start Time:*\n{four_minutes_ago} :alarm_clock:"
                    },
                    {
                        "type": "mrkdwn",
                        "text": "*End Time:*\n{current_time} :clock3:"
                    },
                    {
                        "type": "mrkdwn",
                        "text": "*Engineering Ticket:*\n<{jira_bug_url}|View Ticket> :link:"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Summary:* The reported issue has been resolved and deployed to production."
                }
            }
        ]
    }
}

# FreshDesk templates
FRESHDESK_TEMPLATES = {
    "bug_report": {
        "summary": "Issue with [Component] - [Brief Description] [Account: XXXXX]",
        "description": """<div style="font-size: 18px; font-family: Arial, sans-serif;">
  <p>Hi,</p>
  <p>
    I'm experiencing an issue with [component/feature]. [Describe the problem]
  </p>
  <p>
    This is affecting [impact description]. Please investigate and resolve this as soon as possible.
  </p>
  <p>Thanks,</p>
  <p>[Customer Name]</p>
</div>""",
        "agent_response": """
<div class="support-agent-response">
    <p>Thanks Strudel for the analysis</p>
    
    <p>Engineering team, I was able to reproduce this issue in our staging environment.</p>
    <strong>Environment:</strong>
    <ul>
        <li>OS: Windows 10</li>
        <li>Browser: Chrome</li>
        <li>Version: [version]</li>
        <li>Log-id: [log-id]</li>
    </ul>
    <strong>Steps to reproduce:</strong>
    <ol>
        <li>[Step 1]</li>
        <li>[Step 2]</li>
    </ol>
    <p>Strudelbot please open a jira bug for this issue</p>
</div>
"""
    },
    
    "feature_request": {
        "summary": "Feature Request: [Feature Name] [Account: XXXXX]",
        "description": """<div style="font-size: 18px; font-family: Arial, sans-serif;">
  <p>Hi,</p>
  <p>
    I would like to request a new feature: [feature description]
  </p>
  <p>
    This would help us [business value/use case].
  </p>
  <p>
    Please let me know if this is something you can implement.
  </p>
  <p>
    Thanks,<br>
    [Customer Name]<br>
  </p>
</div>""",
        "agent_response": """
<div class="support-agent-response">
    <p>Thank you for the feature request.</p>
    
    <p>This is an interesting proposal that could benefit our users. I'll create a ticket for our product team to review.</p>
    
    <p>The request will be evaluated based on:</p>
    <ul>
        <li>Technical feasibility</li>
        <li>User impact</li>
        <li>Development effort</li>
        <li>Alignment with product roadmap</li>
    </ul>
    
    <p>I'll keep you updated on the status.</p>
</div>
"""
    }
}

def get_jira_templates() -> Dict[str, Dict]:
    """Get available Jira templates."""
    return JIRA_TEMPLATES

def get_slack_templates() -> Dict[str, Dict]:
    """Get available Slack templates."""
    return SLACK_TEMPLATES

def get_freshdesk_templates() -> Dict[str, Dict]:
    """Get available FreshDesk templates."""
    return FRESHDESK_TEMPLATES

def apply_jira_template(template_name: str, custom_values: Dict[str, Any] = None) -> Dict:
    """Apply a Jira template with optional custom values."""
    if template_name not in JIRA_TEMPLATES:
        raise ValueError(f"Unknown Jira template: {template_name}")
    
    import copy
    template = copy.deepcopy(JIRA_TEMPLATES[template_name])
    
    if custom_values:
        # Apply custom values (placeholder for future enhancement)
        pass
    
    return template

def apply_slack_template(template_name: str, custom_values: Dict[str, Any] = None) -> Dict:
    """Apply a Slack template with optional custom values."""
    if template_name not in SLACK_TEMPLATES:
        raise ValueError(f"Unknown Slack template: {template_name}")
    
    import copy
    template = copy.deepcopy(SLACK_TEMPLATES[template_name])
    
    if custom_values:
        # Apply custom values (placeholder for future enhancement)
        pass
    
    return template

def apply_freshdesk_template(template_name: str, custom_values: Dict[str, Any] = None) -> Dict:
    """Apply a FreshDesk template with optional custom values."""
    if template_name not in FRESHDESK_TEMPLATES:
        raise ValueError(f"Unknown FreshDesk template: {template_name}")
    
    import copy
    template = copy.deepcopy(FRESHDESK_TEMPLATES[template_name])
    
    if custom_values:
        # Apply custom values (placeholder for future enhancement)
        pass
    
    return template
