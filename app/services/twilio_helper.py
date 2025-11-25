import os
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

def send_sms(to_number, message):
    ACCOUNT_SID = os.getenv("TWILIO_SMS_SID")
    AUTH_TOKEN = os.getenv("TWILIO_SMS_AUTH")
    TWILIO_NUMBER = os.getenv("TWILIO_SMS_NUMBER")

    smsclient = Client(ACCOUNT_SID, AUTH_TOKEN)

    sms = smsclient.messages.create(
        body=message,
        from_=TWILIO_NUMBER,
        to=to_number
    )
    return sms.sid

def send_whatsapp(to_number, message):
    ACCOUNT_SID = os.getenv("TWILIO_WHATSAPP_SID")
    AUTH_TOKEN = os.getenv("TWILIO_WHATSAPP_AUTH")
    WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER") 

    wpclient = Client(ACCOUNT_SID, AUTH_TOKEN)

    if not WHATSAPP_NUMBER:
        raise Exception("WHATSAPP_NUMBER not set in .env")
    
    sms = wpclient.messages.create(
        body=message,
        from_=f"whatsapp:{WHATSAPP_NUMBER}",  # must be sandbox number
        to=f"whatsapp:{to_number}"           # Indian number that joined sandbox
    )
    return sms.sid