import requests
import os
from dotenv import load_dotenv

load_dotenv()  # simple load

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


def send_slack_message(message: str):
    if not SLACK_WEBHOOK_URL:
        print("Slack webhook not configured")
        return

    try:
        requests.post(
            SLACK_WEBHOOK_URL,
            json={"text": message},
            timeout=3
        )
    except Exception as e:
        print(f"Slack error: {e}")
