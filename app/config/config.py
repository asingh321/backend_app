# config.py

import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file if available

SMTP_CONFIG = {
    "FROM_EMAIL": os.getenv("FROM_EMAIL"),
    "SMTP_HOST": os.getenv("SMTP_HOST"),
    "SMTP_PORT": int(os.getenv("SMTP_PORT")),
    "SMTP_USER": os.getenv("SMTP_USER"),
    "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
}


STRIPE_SECRET_KEY =  os.getenv("STRIPE_SKEY")  # from Dashboard
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_SKEY")  # from Dashboard