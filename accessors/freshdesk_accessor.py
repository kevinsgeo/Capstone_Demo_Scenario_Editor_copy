from accessors.abstract_accessor import AbstractAccessor
import dotenv
import requests
import os
import json
from time import sleep
from pprint import pprint
class FreshdeskAccessor(AbstractAccessor):
    def __init__(self, system, token, base_url, debug=False):
        if not token:
            token = os.getenv("FRESH_DESK_API_KEY", None)
        if not token:
            raise Exception("FRESH_DESK_API_KEY is not set")
        if not base_url:
            base_url = os.getenv("FRESH_DESK_DOMAIN", None)
        if not base_url:
            raise Exception("FRESH_DESK_DOMAIN is not set")
        super().__init__(system, token, base_url)
        self.debug = debug

    def get_project_issues(self, project_key, max_results=100, page=1):

        url = f"https://{self.base_url}/api/v2/tickets"
        params = {
            "per_page": max_results,
            "page": page,
            "updated_since": "2015-01-19T02:00:00Z",
            "include": 'description'
            }
        response = requests.get(url, auth=(self.token, "X"), params=params)

        if response.status_code == 200:
            result = []
            sleep(3) # avoid hitting the rate limit of Freshdesk
            if self.debug:
                pprint('X-Rate-Limit-Remaining: ' + str(response.headers.get('X-RateLimit-Remaining')))
                pprint('X-Rate-Limit-Total: ' + str(response.headers.get('X-RateLimit-Total')))
                pprint('X-Rate-Limit-Used-CurrentRequest: ' + str(response.headers.get('X-RateLimit-Used-CurrentRequest')))
                pprint('X-Rate-Limit-Reset-Time: ' + str(response.headers.get('Retry-After')))
            result = response.json()
            return result
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            raise Exception(f"Failed to get project issues: {response.status_code}")


    def get_issue(self, issue_key, with_comments=False):
        headers = {
            "Content-Type": "application/json"
        }
        url = f"https://{self.base_url}/api/v2/tickets/{issue_key}"
        response = requests.get(
            url,
            auth=(self.token, "X"),  # 'X' is a dummy password
            headers=headers,
        )

        if response.status_code == 200:
            print(f"Successfully got ticket {issue_key}")
            ticket = response.json()
            if with_comments:
                ticket['comments'] = self.get_issue_comments(issue_key)
                if len(ticket['comments']) > 29:
                    raise Exception(f"Too many comments: {len(ticket['comments'])}")
            return ticket
        else:
            print(f"Failed to create ticket: {response.status_code}")
            print(response.text)
            raise Exception(f"Failed to create ticket: {response.status_code}")


    def create_issue(self, project_key, summary, description, issue_type="Support"):
        payload = {
            "email": "user@example.com",
            "subject": summary,
            "description": description,
            "status": 2,       # 2 = Open
            "priority": 1      # 1 = Low
        }

        headers = {
            "Content-Type": "application/json"
        }
        url = f"https://{self.base_url}/api/v2/tickets"
        response = requests.post(
            url,
            auth=(self.token, "X"),  # 'X' is a dummy password
            headers=headers,
            json=payload
        )

        if response.status_code == 201:
            ticket = response.json()
            print("Ticket created successfully!")
            print(f"Ticket ID: {ticket['id']}")
            return ticket['id']
        else:
            print(f"Failed to create ticket: {response.status_code}")
            print(response.text)
            raise Exception(f"Failed to create ticket: {response.status_code}")


    def get_issue_fields(self, issue_key):
        return self.get_issue(issue_key)
    
    def add_comment_with_attachments(self, issue_key, comment_text, attachments=[]):
        multipart_data = [] 
        for attachment in attachments:
            multipart_data.append(('attachments[]', (attachment, open(attachment, 'rb'), 'image/png')))
        url = f"https://{self.base_url}/api/v2/tickets/{issue_key}/notes"
        r = requests.post(url, 
                          auth = (self.token, "X"),
                          data = {'body': comment_text},
                          files = multipart_data)

        if r.status_code == 201:
            print("Comment with attachment added successfully" )
            return r.json()  # Return the response data so we can extract attachment URLs
        else:
            print("Failed to add comment, errors are displayed below,")
            response = json.loads(r.content)
            print(response["errors"])
            return None

    def add_comment(self, issue_key, comment_text, attachments=[]):
        if len(attachments) > 0:
            return self.add_comment_with_attachments(issue_key, comment_text, attachments)
        payload = {
            "body": comment_text, # should be html
        }
        headers = {
            "Content-Type": "application/json"
        }
        url = f"https://{self.base_url}/api/v2/tickets/{issue_key}/notes"
        response = requests.post(
            url,
            auth=(self.token, "X"),  # 'X' is a dummy password
            headers=headers,
            json=payload,
        )

        if response.status_code == 201:
            return response.json()
        else:
            print(f"Failed to add comment: {response.status_code}")
            print(response.text)
            raise Exception(f"Failed to add comment: {response.status_code}")

    def get_issue_comments(self, issue_key):
        params = {
            "page": 1,
            "per_page": 100
        }
        url = f"https://{self.base_url}/api/v2/tickets/{issue_key}/conversations"
        response = requests.get(url, auth=(self.token, "X"), params=params)
        if response.status_code == 200:
            #pprint('X-Rate-Limit-Total: ' + str(response.headers.get('X-RateLimit-Total')))
            pprint('X-Rate-Limit-Remaining: ' + str(response.headers.get('X-RateLimit-Remaining')))
            #pprint('X-Rate-Limit-Used-CurrentRequest: ' + str(response.headers.get('X-RateLimit-Used-CurrentRequest')))
            #pprint('X-Rate-Limit-Reset-Time: ' + str(response.headers.get('Retry-After')))
            #`pprint('link: ' + str(response.headers.get('link')))
            result = response.json()
            if response.headers.get('link'):
                while True:
                    params['page'] += 1
                    response = requests.get(url, auth=(self.token, "X"), params=params)
                    result.extend(response.json())
                    if not response.headers.get('link'):
                        break
            return result
        else:
            print(f"Failed to get comments: {response.status_code}")
            print(response.text)
            raise Exception(f"Failed to get comments: {response.status_code}")
