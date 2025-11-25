from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.location_model import Location
from app.db.schemas.booking_schemas import BookingCreate, BookingResponse, BookingUpdateStatus
from app.db.models.slot_model import Slot
from app.db.models.user_model import User
from app.db.models.service_model import Service, ServiceCategory
from .transaction import create_transaction
from datetime import datetime
from fastapi.responses import JSONResponse
import traceback

router = APIRouter(prefix="/bookings", tags=["Bookings"])

def to_title_case(category: ServiceCategory) -> str:
    return str(category.value).title()

@router.get("/")
def get_bookings(user_id: int, status: str = None, db: Session = Depends(get_db)):
    try:
        query = db.query(Booking).filter(Booking.user_id == user_id)
        if status:
            query = query.filter(Booking.status == status)

        bookings = query.all()
        if not bookings:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "No bookings found", "bookings": []}
            )

        results = []
        for b in bookings:
            service = db.query(Service).filter(Service.id == b.service_id).first()
            slot = db.query(Slot).filter(Slot.id == b.slot_id).first()
            location = db.query(Location).filter(Location.id == b.location_id).first()

            results.append({
                "id": b.id,
                "user_id": b.user_id,
                "user_name": f"{b.user.first_name} {b.user.last_name}" if b.user else None,
                "slot_id": b.slot_id,
                "slot_date": datetime.combine(slot.date, slot.start_time).strftime("%Y-%m-%d %H:%M:%S") if slot else None,
                "status": b.status,
                "location_id": b.location_id,
                "location_name": location.name if location else None, 
                "guest_id": b.guest_id,
                "service_id": b.service_id,
                "service_name": service.name if service else None,
                "service_category": to_title_case(service.category) if service else None,
                "room_id": b.room_id,
                "is_present": b.is_present
            })

        # Sort by slot_date descending
        results.sort(key=lambda x: datetime.strptime(x["slot_date"], "%Y-%m-%d %H:%M:%S") if x["slot_date"] else datetime.min,
                     reverse=True)

        return JSONResponse(        
            content={"status_code": 200, "message": "Bookings retrieved successfully", "bookings": results}
        )

    except Exception as e:
        print("❌ Exception in get_bookings:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
