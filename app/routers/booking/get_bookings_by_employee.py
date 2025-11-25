from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.user_model import User
from app.db.models.slot_model import Slot
from app.db.models.service_model import Service, ServiceCategory
from fastapi.responses import JSONResponse
from datetime import datetime, date
from typing import Optional
import traceback

router = APIRouter(tags=["Bookings"])

def to_title_case(category: ServiceCategory) -> str:
    return str(category.value).title() if category else None

@router.get("/get_bookings_by_employee")
def get_bookings_by_employee(
    employee_id: Optional[int] = Query(None, description="Filter by employee ID"),
    booking_date: Optional[date] = Query(None, description="Filter by booking date, default today"),
    limit: int = Query(20, ge=1, description="Number of records to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    order_by: str = Query("desc", description="Order by slot datetime: 'asc' or 'desc'"),
    db: Session = Depends(get_db)
):
    """
    Get bookings for front desk by employee with pagination, search, ordering, and date filter.
    If employee_id is not provided, fetch all bookings for the given date (today by default).
    """
    try:

        print("employee_id =", employee_id)
        print("booking_date =", booking_date)
        print("limit =", limit)
        print("offset =", offset)
        print("order_by =", order_by)

        # Default to today if booking_date not provided
        if not booking_date:
            booking_date = datetime.today().date()

        # Validate order_by
        order_by = order_by.lower()
        if order_by not in ["asc", "desc"]:
            return JSONResponse(
                status_code=400,
                content={"status_code": 400, "message": "order_by must be 'asc' or 'desc'"}
            )

        # Base query: join Booking and Slot for date filtering
        query = db.query(Booking).join(Slot, Booking.slot_id == Slot.id)
        query = query.filter(Slot.date == booking_date)

        # Filter by employee if provided
        if employee_id:
            query = query.filter(Booking.employee_id == employee_id)

        total = query.count()

        # Pagination
        bookings = query.offset(offset).limit(limit).all()

        if not bookings:
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "No bookings found", "bookings": [], "total": 0}
            )

        results = []
        for b in bookings:
            user = db.query(User).filter(User.id == b.user_id).first()
            service = db.query(Service).filter(Service.id == b.service_id).first()
            slot = db.query(Slot).filter(Slot.id == b.slot_id).first()

            results.append({
                "id": b.id,
                "user_id": b.user_id,
                "user_name": f"{user.first_name} {user.last_name}" if user else None,
                "slot_id": b.slot_id,
                "slot_start": slot.start_time.strftime("%H:%M:%S") if slot and slot.start_time else None,
                "slot_end": slot.end_time.strftime("%H:%M:%S") if slot and slot.end_time else None,
                "slot_date": slot.date.strftime("%Y-%m-%d") if slot and slot.date else None,
                "status": b.status,
                "location_id": b.location_id,
                "guest_id": b.guest_id,
                "service_id": b.service_id,
                "service_name": service.name if service else None,
                "service_category": to_title_case(service.category) if service else None,
                "room_id": b.room_id,
                "employee_id": b.employee_id,
                "is_present": b.is_present,
                "created_at": b.created_at.strftime("%Y-%m-%d %H:%M:%S") if b.created_at else None,
                "updated_at": b.updated_at.strftime("%Y-%m-%d %H:%M:%S") if b.updated_at else None
            })

        # Sort by slot_date + slot_start
        results.sort(
            key=lambda x: datetime.strptime(
                (x["slot_date"] or "1970-01-01") + " " + (x["slot_start"] or "00:00:00"),
                "%Y-%m-%d %H:%M:%S"
            ),
            reverse=(order_by == "desc")
        )

        return JSONResponse(
            status_code=200,
            content={
                "status_code": 200,
                "message": "Bookings retrieved successfully",
                "total": total,
                "bookings": results
            }
        )

    except Exception as e:
        print("❌ Exception in get_bookings_by_employee:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
