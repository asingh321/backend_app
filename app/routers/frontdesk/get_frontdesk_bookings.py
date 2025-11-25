from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.slot_model import Slot
from app.db.models.user_model import User
from app.db.models.service_model import Service, ServiceCategory
from fastapi.responses import JSONResponse
from datetime import datetime, date
import traceback

router = APIRouter(prefix="/frontdesk", tags=["Frontdesk"])

def to_title_case(category: ServiceCategory) -> str:
    return str(category.value).title() if category else None

@router.get("/frontdesk")
def get_frontdesk_bookings(
    search: str = Query(None, description="Search by employee or user name"),
    db: Session = Depends(get_db)
):
    """
    Get bookings for front desk employees.
    - If search is provided → filter by user or employee name
    - If no search → show all bookings for today
    """
    try:
        today = date.today()
        bookings = db.query(Booking).filter(func.date(Booking.created_at) == today).all()
        if bookings is None or len(bookings) == 0:
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "No bookings found", "bookings": None}
            )

        results = []
        for b in bookings:
            user = db.query(User).filter(User.id == b.user_id).first()
            employee = db.query(User).filter(User.id == b.employee_id).first() if b.employee_id else None
            service = db.query(Service).filter(Service.id == b.service_id).first()
            slot = db.query(Slot).filter(Slot.id == b.slot_id).first()

            # Skip if slot is missing or date/start_time/end_time is None
            if not slot:
                continue
            slot_date_str = slot.date.strftime("%Y-%m-%d") if slot.date else None
            slot_start_str = slot.start_time.strftime("%H:%M:%S") if slot.start_time else None
            slot_end_str = slot.end_time.strftime("%H:%M:%S") if slot.end_time else None

            # Only show today's bookings if search is not provided
            if not search and slot.date != today:
                continue

            user_name = f"{user.first_name} {user.last_name}" if user else None
            employee_name = f"{employee.first_name} {employee.last_name}" if employee else None

            # Apply search filter
            if search:
                if search.lower() not in (user_name or "").lower() and search.lower() not in (employee_name or "").lower():
                    continue

            results.append({
                "id": b.id,
                "user_id": b.user_id,
                "user_name": user_name,
                "slot_id": b.slot_id,
                "slot_start": slot_start_str,
                "slot_end": slot_end_str,
                "slot_date": slot_date_str,
                "status": b.status,
                "location_id": b.location_id,
                "guest_id": b.guest_id,
                "service_id": b.service_id,
                "service_name": service.name if service else None,
                "service_category": to_title_case(service.category) if service else None,
                "room_id": b.room_id,
                "employee_id": b.employee_id,
                "employee_name": employee_name,
                "is_present": b.is_present,
                "created_at": b.created_at.strftime("%Y-%m-%d %H:%M:%S") if b.created_at else None,
                "updated_at": b.updated_at.strftime("%Y-%m-%d %H:%M:%S") if b.updated_at else None
            })

        # Sort by slot_date + start_time descending safely
        results.sort(key=lambda x: (
            datetime.strptime(
                (x["slot_date"] or "1970-01-01") + " " + (x["slot_start"] or "00:00:00"),
                "%Y-%m-%d %H:%M:%S"
            )
        ), reverse=True)

        return JSONResponse(
            status_code=200,
            content={"status_code": 200, "message": "Bookings retrieved successfully", "bookings": results}
        )

    except Exception as e:
        print("❌ Exception in get_frontdesk_bookings:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
