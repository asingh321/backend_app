# routers/notifications.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.device_token_model import DeviceToken
from app.services.notifications import send_push_notification

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.post("/send-all")
def send_to_all_users(body: str, title: str = "Notification", db: Session = Depends(get_db)):
    # fetch all tokens
    tokens = db.query(DeviceToken.token).all()
    token_list = [t[0] for t in tokens]

    if not token_list:
        return {"message": "No device tokens found."}

    result = send_push_notification(token_list, body, title)
    return {"status": "done", "result": result}
