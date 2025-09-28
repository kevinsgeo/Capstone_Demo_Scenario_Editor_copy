class AbstractAccessor:
    def __init__(self, system, token, base_url):
        self.system = system
        self.token = token
        self.base_url = base_url

    def get_projects(self):
        raise NotImplementedError("Not implemented - get_projects")

    def get_project_issues(self, project_key, max_results=50):
        raise NotImplementedError("Not implemented - get_project_issues")

    def add_comment(self, issue_key, comment_text, adf=False, attachments=[]):
        raise NotImplementedError("Not implemented - add_comment")

    def add_attachment(self, issue_key, attachment_path):
        raise NotImplementedError("Not implemented - add_attachment")

    def add_comment_adf(self, issue_key, comment_adf):
        raise NotImplementedError("Not implemented - add_comment_adf -- only for jira")  

    def get_project_issue_types(self, project_key):
        raise NotImplementedError("Not implemented - get_project_issue_types")

    def get_issue_fields(self, issue_key):
        raise NotImplementedError("Not implemented - get_issue_fields")

    def create_issue(self, project_key,  summary, description, issue_type="Support"):
        raise NotImplementedError("Not implemented - create_issue")

    def get_project_issue_types(self, project_key):
        raise NotImplementedError("Not implemented - get_project_issue_types")

    def close_issues_by_date(self, project_key, before_date):   
        raise NotImplementedError("Not implemented - close_issues_by_date")

    def get_user_permissions(self, project_key, issue_key=None):
        raise NotImplementedError("Not implemented - get_user_permissions")

    def create_issue(self, project_key, summary, description, issue_type="Support"):
        raise NotImplementedError("Not implemented - create_issue")
    
    def get_issue(self, issue_key, with_comments=False):
        raise NotImplementedError("Not implemented - get_issue")

    def get_issue_comments(self, issue_key):
        raise NotImplementedError("Not implemented - get_issue_comments")
