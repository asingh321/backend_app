from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
import traceback

from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.user_model import User
from app.db.models.service_model import Service
from app.db.models.slot_model import Slot

router = APIRouter(prefix="/frontdesk", tags=["Frontdesk"])


@router.get("/today-summary")
def get_today_summary(
    db: Session = Depends(get_db)
    ):
    try:
        now = datetime.now()
        today = now.date()
        tomorrow = today + timedelta(days=1)

        # 1️⃣ Count totals
        summary = (
            db.query(
                func.count(Booking.id).label("total"),
                func.sum(case((Booking.is_present == True, 1), else_=0)).label("present"),
                func.sum(case((Booking.is_present == False, 1), else_=0)).label("absent")
            )
            .filter(Booking.created_at >= today, Booking.created_at < tomorrow)
            .first()
        )
        total = summary.total or 0
        present = summary.present or 0
        absent = summary.absent or 0

        # 2️⃣ Detailed list
        details = (
            db.query(
                Booking.id,
                Booking.is_present,
                Booking.created_at,
                func.concat(User.first_name, " ", User.last_name).label("customer_name"),
                Service.name.label("service_name"),
                Slot.start_time,
                Slot.end_time,
            )
            .join(User, User.id == Booking.user_id)
            .join(Service, Service.id == Booking.service_id)
            .join(Slot, Slot.id == Booking.slot_id)
            .filter(Booking.created_at >= today, Booking.created_at < tomorrow)
            .order_by(Slot.start_time.asc())
            .all()
        )

        print(f"📋 {len(details)} booking details fetched.")
        now_time = now.time()
        detail_list = []

        if not details:
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"message": "No bookings found for today"}
            )
        
        for row in details:
            is_future = row.start_time > now_time
            detail_list.append({
                "booking_id": row.id,
                "customer": row.customer_name,
                "service": row.service_name,
                "start_time": row.start_time.strftime("%H:%M"),
                "end_time": row.end_time.strftime("%H:%M"),
                "is_present": row.is_present,
                "status": "upcoming" if is_future else "past"
            })

        # ✅ Return JSONResponse
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Today's booking summary retrieved successfully",
                "today": today.strftime("%Y-%m-%d"),
                "total": total,
                "present": present,
                "absent": absent,
                "data": detail_list
            }
        )

    except Exception as e:
        print("❌ Exception in get_today_summary:", e)
        print(traceback.format_exc())
        print("❌ Traceback:", traceback.format_exc())

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )


