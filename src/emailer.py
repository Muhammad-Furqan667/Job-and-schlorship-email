# src/emailer.py
import os
import logging
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

RESEND_API_URL = "https://api.resend.com/emails"


def send_digest(html_content: str) -> bool:
    """
    Send the HTML digest email via Resend API.
    Returns True on success, False on failure.
    """
    api_key = os.getenv("RESEND_API_KEY")
    sender = os.getenv("EMAIL_SENDER")        # e.g. onboarding@resend.dev for testing
    recipient = os.getenv("EMAIL_RECIPIENT")  # your personal email

    if not all([api_key, sender, recipient]):
        logger.error("Resend credentials missing — check RESEND_API_KEY, EMAIL_SENDER, EMAIL_RECIPIENT in .env")
        return False

    subject = f"Daily Digest — {datetime.now().strftime('%A, %B %d')}"

    try:
        response = requests.post(
            RESEND_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": sender,
                "to": [recipient],
                "subject": subject,
                "html": html_content,
            },
            timeout=10,
        )

        if response.status_code == 200:
            logger.info(f"Digest sent successfully via Resend to {recipient}")
            return True
        else:
            logger.error(f"Resend API error {response.status_code}: {response.json()}")
            return False

    except requests.exceptions.Timeout:
        logger.error("Resend API request timed out")
        return False
    except Exception as e:
        logger.error(f"Unexpected error sending via Resend: {e}")
        return False
