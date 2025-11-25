from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.slot_model import Slot
from fastapi.responses import JSONResponse
import traceback

router = APIRouter(prefix="/bookings", tags=["Bookings"])

@router.put("/cancel/{booking_id}")
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    try:
        # 1️⃣ Find the booking
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "Booking not found"}
            )

        # 2️⃣ Find and update the related slot
        slot = db.query(Slot).filter(Slot.id == booking.slot_id).first()
        if slot:
            slot.is_booked = False
            db.add(slot)

        # 3️⃣ Mark booking as deleted
        booking.is_deleted = True
        booking.status = "cancelled"  # optional status update
        db.add(booking)

        # 4️⃣ Commit changes
        db.commit()
        db.refresh(booking)

        return JSONResponse(
            status_code=200,
            content={
                "message": "Booking cancelled successfully",
                "booking_id": booking.id,
                "slot_id": slot.id if slot else None
            }
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in cancel_booking:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
