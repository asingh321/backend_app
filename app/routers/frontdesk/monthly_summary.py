from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from fastapi.responses import JSONResponse
from datetime import datetime, date
import traceback

from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.slot_model import Slot

router = APIRouter(prefix="/frontdesk", tags=["Frontdesk"])

@router.get("/monthly-summary")
def get_monthly_booking_counts(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db)
):
    try:
        # Month range
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        # ------------------------------------------------------
        # GROUP BY Appointment Date (Slot.start_time)
        # ------------------------------------------------------
        daily_counts = (
            db.query(
                func.date(Booking.created_at).label("booking_date"),
                func.count(Booking.id).label("total"),
                func.sum(case((Booking.is_present == True, 1), else_=0)).label("present"),
                func.sum(case((Booking.is_present == False, 1), else_=0)).label("absent")
            )
            .filter(
                Booking.created_at >= start_date,
                Booking.created_at < end_date,
                Booking.is_deleted == False
            )
            .group_by(func.date(Booking.created_at))
            .order_by(func.date(Booking.created_at))
            .all()
        )


        results = []
        for row in daily_counts:
            results.append({
                "date": str(row.booking_date),   # ← FIXED
                "total": row.total or 0,
                "present": row.present or 0,
                "absent": row.absent or 0
            })

        if not results:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "No bookings found for the specified month and year",
                    "data": []
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Monthly booking counts retrieved successfully",
                "data": results
            }
        )

    except Exception as e:
        print("❌ Exception in get_monthly_booking_counts:", e)
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
