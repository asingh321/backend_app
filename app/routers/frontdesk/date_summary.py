from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from fastapi.responses import JSONResponse
from datetime import date, datetime
import traceback

from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.user_model import User
from app.db.models.service_model import Service
from app.db.models.slot_model import Slot

router = APIRouter(prefix="/frontdesk", tags=["Frontdesk"])


@router.get("/date-summary")
def get_date_summary(
    target_date: date = Query(...),
    db: Session = Depends(get_db)
):
    try:
        # ------------------ DATE RANGE ------------------
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())

        # ------------------ TOTAL COUNTS ------------------
        summary = (
            db.query(
                func.count(Booking.id).label("total"),
                func.sum(case((Booking.is_present == True, 1), else_=0)).label("present"),
                func.sum(case((Booking.is_present == False, 1), else_=0)).label("absent"),
            )
            .join(Slot, Slot.id == Booking.slot_id)
            .filter(
                Booking.is_deleted == False,
                Booking.created_at >= start_of_day,
                Booking.created_at < end_of_day
            )
            .first()
        )

        total = summary.total or 0
        present = summary.present or 0
        absent = summary.absent or 0

        # ------------------ DETAILED BOOKINGS ------------------
        query = (
            db.query(
                Booking.id.label("booking_id"),
                Booking.is_present,
                Slot.start_time,
                Slot.end_time,
                User.full_name.label("customer_name"),
                Service.name.label("service_name"),
            )
            .join(User, User.id == Booking.user_id)
            .join(Service, Service.id == Booking.service_id)
            .join(Slot, Slot.id == Booking.slot_id)
            .filter(
                Booking.is_deleted == False,
                Booking.created_at >= start_of_day,
                Booking.created_at < end_of_day
            )
            .order_by(Booking.id.asc())
        )

        rows = query.all()

        now = datetime.now()
        detail_list = []

        for row in rows:
            slot_time = row.start_time  # FIXED — already a time object

            if target_date < now.date():
                booking_status = "past"
            elif target_date > now.date():
                booking_status = "upcoming"
            else:
                booking_status = "upcoming" if slot_time > now.time() else "past"

            detail_list.append({
                "booking_id": row.booking_id,
                "customer": row.customer_name,
                "service": row.service_name,
                "start_time": row.start_time.strftime("%H:%M"),
                "end_time": row.end_time.strftime("%H:%M"),
                "is_present": row.is_present,
                "status": booking_status
            })


        return JSONResponse(
            status_code=200,
            content={
                "status_code": 200,
                "message": "Booking summary retrieved successfully",
                "date": str(target_date),
                "total": total,
                "present": present,
                "absent": absent,
                "data": detail_list
            }
        )

    except Exception as e:
        print("❌ Error:", e)
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)},
        )
