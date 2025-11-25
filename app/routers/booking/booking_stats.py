# app/routers/user_stats.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, date
from app.db.database import get_db
from app.db.models.booking_model import Booking

router = APIRouter(prefix="/booking", tags=["Bookings"])


@router.get("/booking-count")
def booking_stats(
    filter: str = Query("today", enum=["today", "present", "absent"]),
    db: Session = Depends(get_db)
):
    """
    Returns booking count based on filter:
    - today: All bookings created today
    - present: Bookings created today where is_present=True
    - absent: Bookings created today where is_present=False
    """
    today = date.today()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())

    # Base query: bookings not deleted and created today
    query = db.query(Booking).filter(
        Booking.is_deleted == False,
        Booking.created_at >= start_of_day,
        Booking.created_at <= end_of_day
    )

    if filter == "present":
        query = query.filter(Booking.is_present == True)
    elif filter == "absent":
        query = query.filter(Booking.is_present == False)
    # filter == "today" → no extra condition

    count = query.count()

    return {
        "status_code": 200,
        "filter": filter,
        "count": count
    }
