# notifier.py
import os
import asyncio
from dotenv import load_dotenv
load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")

TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM")

import aiosmtplib
from email.message import EmailMessage

async def send_email_async(to_email: str, subject: str, body: str, from_email: str = None):
    from_email = from_email or SMTP_USER
    msg = EmailMessage()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    if not SMTP_HOST or not SMTP_USER or not SMTP_PASS:
        print("SMTP config not found; email not sent. body:")
        print(body)
        return False

    try:
        await aiosmtplib.send(
            msg,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            start_tls=True,
            username=SMTP_USER,
            password=SMTP_PASS,
        )
        return True
    except Exception as e:
        print("Failed to send email:", e)
        return False

def send_sms(to_phone: str, body: str):
    if not TWILIO_SID or not TWILIO_TOKEN or not TWILIO_FROM:
        print("Twilio not configured, SMS not sent. body:", body)
        return False
    from twilio.rest import Client
    client = Client(TWILIO_SID, TWILIO_TOKEN)
    try:
        client.messages.create(body=body, from_=TWILIO_FROM, to=to_phone)
        return True
    except Exception as e:
        print("Twilio send failed:", e)
        return False
