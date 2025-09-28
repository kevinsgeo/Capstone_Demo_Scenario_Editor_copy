import requests
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

class SlackBaseClient:
    def __init__(self, token: str):
        self.client = WebClient(token=token)

    def send_message(self, channel: str, text: str, blocks: list = None) -> bool:
        try:
            response = self.client.chat_postMessage(
                channel=channel,
                text=text,
                blocks=blocks
            )
            print(f"Message sent to {channel}, timestamp: {response['ts']}")
            return True
        except SlackApiError as e:
            print(f"Slack API Error: {e.response['error']}")
            raise e

    def send_via_webhook(self, text: str, blocks: list = None, webhook_url: str = None) -> bool:
            if not webhook_url:
                print("Webhook URL not provided.")
                raise ValueError("Webhook URL not provided.")

            payload = {"text": text}
            if blocks:
                payload["blocks"] = blocks

            try:
                response = requests.post(webhook_url, json=payload)
                if response.status_code == 200:
                    print("Message sent via webhook.")
                    return True
                else:
                    print(f"Webhook Error: {response.status_code} - {response.text}")
                    return False
            except requests.RequestException as e:
                print(f"Request Exception: {e}")
                return False



    def _test_permissions(self):    
        try:
            response = self.client.auth_test()
            print(f"✅ Authentication successful: {response['ok']}")
            print("Authorized as:", response['user'])
            print("Scopes:", response['scopes'])
            print("Bot ID:", response['bot_id'])
            print("Team ID:", response['team'])
            print("User ID:", response['user_id'])
            print("API URL:", response['api_url'])
            print("Bot User ID:", response['bot_user_id'])
            return True
        except SlackApiError as e:
            print(f"❌ Error testing permissions: {e.response['error']}")
            return False

    def get_all_conversations(self):
        """
        Fetches a list of channels the user/bot is a member of.
        Key points:
        Returns a list of channel metadata (not messages).
        Helpful to discover what channels are available to the user/bot.
        """
        all_channels = []
        cursor = None

        while True:
            try:
                response = self.client.users_conversations(
                    types="public_channel,private_channel,mpim,im",
                    limit=100,
                    cursor=cursor
                )
                channels = response.get("channels", [])
                all_channels.extend(channels)
                print(f"Fetched {len(channels)} channels, total so far: {len(all_channels)}")
                # Check if there's a next page
                cursor = response.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break  # No more pages

            except Exception as e:
                print(f"Error fetching conversations: {e}")
                print(f"Error type: {type(e)}")
                print(f"Error message: {e}")
                raise e
        return all_channels

    def get_channel_messages(self, channel_id: str, limit: int = 100, cursor: str = None):
        """
        Fetches messages from a specific channel.
        """
        messages = []
        cursor = None

        while True:
            try:
                response = self.client.conversations_history(
                    channel=channel_id,
                    limit=limit,
                    cursor=cursor
                )
                messages.extend(response.get("messages", []))
                print(f"Fetched {len(messages)} messages, total so far: {len(messages)}")
                cursor = response.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break  # No more pages

            except Exception as e:
                print(f"Error fetching messages: {e}")
                print(f"Error type: {type(e)}")
                print(f"Error message: {e}")
                raise e 
        return messages
