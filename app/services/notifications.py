from firebase_admin import messaging
from app.config.firebase_config import firebase_admin  # ensures initialized

def send_push_notification(token: str, title: str, body: str):
    """Send push notification to a specific device using its FCM token."""
    message = messaging.Message(
        notification=messaging.Notification(
            title=title,
            body=body,
        ),
        token=token,
    )

    response = messaging.send(message)
    print("✅ Successfully sent message:", response)
    return response
