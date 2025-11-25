from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models.booking_model import Booking
from app.db.models.user_model import User
from app.db.models.device_token_model import DeviceToken   # <-- model where you store tokens
from app.services.notifications import send_push_notification


def check_upcoming_bookings():
    """Check DB bookings and send reminder notifications"""
    db: Session = SessionLocal()

    try:
        now = datetime.now()
        upcoming = now + timedelta(minutes=30)

        # ✅ Get bookings in the next 30 mins
        bookings = (
            db.query(Booking)
            .filter(Booking.slot_date > now, Booking.slot_date <= upcoming)
            .all()
        )

        for b in bookings:
            user = db.query(User).filter(User.id == b.user_id).first()
            token = (
                db.query(DeviceToken.token)
                .filter(DeviceToken.user_id == b.user_id)
                .scalar()
            )

            if token:
                send_push_notification(
                    token,
                    "Upcoming Booking Reminder",
                    f"Hi {user.name}, your {b.service.name} starts at "
                    f"{b.slot_date.strftime('%Y-%m-%d %H:%M')}"
                )
    finally:
        db.close()
