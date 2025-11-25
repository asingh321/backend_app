from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.device_token_model import DeviceToken
from app.services.notifications import send_push_notification


router = APIRouter(prefix="/device", tags=["Device"])

@router.post("/save-device-token")
def save_device_token(user_id: int, token: str, db: Session = Depends(get_db)):
    # Check if token already exists
    existing = db.query(DeviceToken).filter(DeviceToken.token == token).first()
    if not existing:
        db_token = DeviceToken(user_id=user_id, token=token)
        db.add(db_token)
        db.commit()
        db.refresh(db_token)
    return {"status": "ok"}


@router.post("/send-notification/")
async def send_notification(user_token: str, title: str, body: str):
    result = send_push_notification(user_token, title, body)
    return {"status": "sent", "response": result}