import json
import re
import requests
from requests.auth import HTTPBasicAuth
from jira import JIRA, JIRAError
jira_field_schema_explanation = {
    "id": "The unique identifier for the field. For custom fields, it usually looks like 'customfield_XXXXX'.",
    "key": "The internal key for the field, often the same as 'id'. In newer APIs, this may vary.",
    "name": "The human-readable display name of the field as seen by users in the Jira UI.",
    "custom": "A boolean indicating whether the field is a custom field (True) or a system field (False).",
    "orderable": "Indicates whether the field can appear on issue creation or edit screens (i.e., whether users can set or change its value).",
    "navigable": "Indicates whether the field can be displayed in the issue navigator (issue list views).",
    "searchable": "Indicates whether the field can be used in JQL (Jira Query Language) searches.",
    "clauseNames": "A list of names and aliases that can be used to reference this field in JQL queries.",
    "schema": {
        "type": "The data type of the field's value (e.g., 'string', 'number', 'user', 'option', 'array').",
        "items": "If the field is an array, this defines the type of items within the array.",
        "system": "For system fields, this specifies the internal Jira field key (e.g., 'summary', 'description').",
        "custom": "For custom fields, this identifies the type of custom field (e.g., select list, multi-select, user picker).",
        "customId": "The numeric ID uniquely identifying the custom field in the Jira instance."
    }
}

jira_builtin_fields = {
    "Issue Key": "Unique identifier for the issue, formatted as 'PROJECT-123'.",
    "Summary": "Short, mandatory title of the issue.",
    "Description": "Detailed explanation of the issue.",
    "Project": "The project to which the issue belongs.",
    "Issue Type": "Category of the issue (e.g., Bug, Task, Story).",
    "Priority": "Importance or urgency of the issue (e.g., High, Low).",
    "Status": "Current state of the issue (e.g., To Do, In Progress, Done).",
    "Resolution": "Final outcome of the issue (e.g., Fixed, Won't Fix, Duplicate).",
    "Reporter": "User who created the issue.",
    "Assignee": "User currently responsible for the issue.",
    "Created": "Timestamp when the issue was created.",
    "Updated": "Timestamp when the issue was last modified.",
    "Resolved": "Timestamp when the issue was resolved.",
    "Status Category Changed Date": "Timestamp when the issue's status category last changed (e.g., to In Progress, Done).",
    "Due Date": "Target completion date of the issue.",
    "Environment": "Environment or system context for the issue.",
    "Labels": "Tags for categorizing issues.",
    "Components": "Subsections or modules within a project.",
    "Affects Version(s)": "Versions of the project that are impacted by the issue.",
    "Fix Version(s)": "Versions where the issue is (or will be) resolved.",
    "Attachments": "Files attached to the issue.",
    "Comment": "Structured list of comments (author, timestamp, body) via API key 'comment'.",
    "Comments": "User-facing comment section in the UI.",
    "Time Tracking": "Tracks estimated, remaining, and logged work time.",
    "Original Estimate": "Initial time estimate to resolve the issue.",
    "Remaining Estimate": "Time remaining to complete the issue.",
    "Time Spent": "Total time logged against the issue.",
    "Worklog": "Detailed work entries on the issue.",
    "Votes": "Number of users who have voted for the issue.",
    "Watchers": "Number of users watching the issue for updates.",
    "Linked Issues": "Issues related to this one (blocks, duplicates, relates to, etc.).",
    "Security Level": "Issue visibility based on security scheme.",
    "Epic Name": "Name given to an Epic (Jira Software).",
    "Epic Link": "Link connecting this issue to its Epic (Jira Software).",
    "Sprint": "Agile sprint that the issue is assigned to (Jira Software).",
    "Story Points": "Agile effort estimate (Jira Software).",
    "Parent": "Parent issue for sub-tasks.",
}

class JiraAccessor:
    def __init__(self, jira_server, jira_email, jira_token):
        try:
            jira = JIRA(server=jira_server,
            basic_auth=(jira_email, jira_token),  # Jira Cloud: a username/token tuple
            )
        except JIRAError as e:
            raise e
        self.jira = jira
        self.token = jira_token
        self.jira_server = jira_server
        self.jira_email = jira_email
    def get_issue(self, issue_key):
        issue_key_pattern = r'([A-Z]+)-(\d+)'
        assert re.match(issue_key_pattern, issue_key), f"Issue key {issue_key} does not match the pattern {issue_key_pattern}"
        try:
            issue = self.jira.issue(issue_key, expand='changelog')
            issue_dict = issue.raw
            return issue_dict
        except Exception as e:
            raise e
    def get_projects(self):
        try:
            projects = self.jira.projects()
            return projects
        except Exception as e:
            raise e


    def get_project_issues(self, project_key, max_results=50):
        """Fetch all issues in a given project."""
        try:
            jql_query = f'project="{project_key}" ORDER BY created DESC'
            issues = self.jira.search_issues(jql_query, maxResults=max_results)
            return issues
        except Exception as e:
            print(f"Error fetching issues: {e}")
            raise

    def add_comment(self, issue_key, comment_text, adf=False):
        """Adds a comment to a Jira issue."""
        try:
            issue = self.jira.issue(issue_key)
            comment = self.jira.add_comment(issue, comment_text)
            return comment
        except Exception as e:
            print(f"Error adding comment: {e}")
            raise

    def add_attachment(self, issue_key, attachment_path):
        with open(attachment_path, "rb") as file:
            attachment = self.jira.add_attachment(issue=issue_key, attachment=file)
            return attachment
    def add_comment_adf(self, issue_key, comment_adf):

        url = f"https://shtrudelbots.atlassian.net/rest/api/3/issue/{issue_key}/comment"

        auth = HTTPBasicAuth("support@strudelbots.com", self.token)

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json;charset=utf-8",
        }
        payload = {"body": comment_adf,
                   "properties": [ {
                       "key": "sd.public.comment",
                       "value": {
                           "internal": True
                       }
                   } ]
        }
        params = payload
        response = requests.request(
            "POST",
            url,
            headers=headers,
            auth=auth,
            json=params
        )

        if response.status_code != 201:
            raise Exception(response.text)

    def get_issue_transitions(self, issue_key):
        return self.jira.transitions(issue_key)

    def transition_issue(self, issue_key, transition_id):
        self.jira.transition_issue(issue_key, transition_id)

    def close_issues_by_date(self, project_key, before_date):
        try:
            # JQL query to find issues created before the given date
            jql_query = (f'project="{project_key}" AND created <= {before_date} AND status != Done '
                         f'AND status != Canceled AND status != Closed')

            issues = self.jira.search_issues(jql_query, maxResults=100)

            if not issues:
                print(f"No issues found before {before_date} to close.")
                return

            print(f"Closing {len(issues)} issues in project {project_key} created before {before_date}...")

            for issue in issues:
                if issue.fields.status.name in ['Done', 'Canceled', 'Closed']:
                    continue
                if issue.key in self.never_delete:
                    continue
                transitions = self.jira.transitions(issue)
                assert transitions
                transition_id = None
                transition_name = None

                # Find the correct transition ID for the desired status
                for transition in transitions:
                    if transition["name"].lower() in ["cancel request", "mark as done"]:
                        transition_id = transition["id"]
                        transition_name = transition["name"]
                        break

                if transition_id:
                    self.jira.transition_issue(issue, transition_id)
                    print(f"- Issue {issue.key} closed (moved to '{transition_name}').")
                else:
                    print(f"- Issue {issue.key} could not be closed (transition '{transition_name}' not found).")

        except Exception as e:
            print(f"Error closing old issues: {e}")

    def create_issue(self, project_key,
                     summary, description, issue_type="Support", adf=False, parent_issue_key=None):
        """Creates a new Jira issue."""
        try:
            if adf:
                issue_key = self._create_issue_adf(project_key, summary, description, issue_type, parent_issue_key)
                return issue_key
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,
                'issuetype': {'name': issue_type},
                'parent': {'key':parent_issue_key} if parent_issue_key else None
            }
            new_issue = self.jira.create_issue(fields=issue_dict)
            print(f"Issue created successfully: {new_issue.key}")
            return new_issue.key
        except Exception as e:
            print(f"Error creating issue: {e}")
            raise

    
    def get_project_issue_types(self, project_key):
        try:
        # Get all issue types available in the project
            issue_types = self.jira.issue_types_for_project(project_key)

            if not issue_types:
                print(f"No issue types found for project {project_key}")
                return []

        # Print and return issue types
            #print(f"Issue types available in project {project_key}:")
            issue_type_names = [issue_type.name for issue_type in issue_types]

            #for issue_type in issue_type_names:
            #    print(f"- {issue_type}")

            return issue_type_names
        except Exception as e:
            print(f"Error fetching issue types for project {project_key}: {e}")
            raise


    def get_issue_fields(self, issue_key):
        try:
            # Fetch the issue from Jira
            issue = self.jira.issue(issue_key)

            # Extract all fields
            fields = issue.raw["fields"]

            return fields
        except Exception as e:
            print(f"Error fetching issue {issue_key}: {e}")
            raise e

    def get_fields(self):
        return self.jira.fields()
    
    def get_fields_mapping(self):
        fields = self.get_fields()
        result = {}
        for field in fields:
            field_name = field["name"]
            field_description = self.get_field_description(field_name)
            result[field["id"]] = {
                "name": field["name"],
                "custom": field.get("custom", False),
                "schema": field.get("schema", {}),
                "navigable": field.get("navigable", False),
                "scope": field.get("scope", {}),
                "description": field_description,
            }
        return result
    def get_field_description(self, field_name):
        return jira_builtin_fields.get(field_name, "")
    def get_custom_fields_mapping(self):
        fields = self.get_fields()
        result = {}
        for field in fields:
            if 'customfield_' in field["id"]:
                result[field["id"]] = {
                    "name": field["name"],
                    "custom": field.get("custom", False),
                    "schema": field.get("schema", {}),
                }
        return result
    def get_user_permissions(self, project_key, issue_key=None):
        try:
            permissions = [
                    "BROWSE_PROJECTS", "EDIT_ISSUES", "ASSIGN_ISSUES",
                    "TRANSITION_ISSUES", "DELETE_ISSUES"
                ]

            # Call Jira API to check permissions
            permissions = self.jira.my_permissions(projectKey=project_key,
                                                   permissions=permissions)

            # Extract relevant data
            granted_permissions = {
                perm: details["havePermission"]
                for perm, details in permissions["permissions"].items()
            }

            # Print and return the permissions
            print(f"Permissions for user (Project: {project_key}, Issue: {issue_key}):")
            for perm, granted in granted_permissions.items():
                status = "✅ Granted" if granted else "❌ Denied"
                print(f"- {perm}: {status}")

            return granted_permissions
        except Exception as e:
            print(f"Error fetching permissions: {e}")
            raise
    def _create_issue_adf(self, project_key, summary, description, issue_type, parent_issue_key=None):
        headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
        }

        payload = {
            "fields": {
                "project": {
            "key": project_key
        },
        "summary": summary,
        "issuetype": {
            "name": issue_type },
        "parent": {
            "key": parent_issue_key if parent_issue_key else None
        },
        "description": description,
        }
    }
        response = requests.post(
            f"{self.jira_server}/rest/api/3/issue",
            headers=headers,
            data=json.dumps(payload),
            auth=HTTPBasicAuth(self.jira_email, self.token)
        )
        if response.status_code != 201:
            raise Exception(response.text)
        return response.json()["key"]
    
    def get_issue_link_types(self):
        return self.jira.issue_link_types()
