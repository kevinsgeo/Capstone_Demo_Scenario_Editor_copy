from slack_sdk.errors import SlackApiError
from accessors.slack_base_client import SlackBaseClient
from slack_sdk.errors import SlackApiError

class SlackBotClient(SlackBaseClient):
    def __init__(self, token: str):
        assert 'xoxb' in token, "Token must be a bot token"
        super().__init__(token)
