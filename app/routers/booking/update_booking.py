from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.schemas.booking_schemas import BookingCreate, BookingResponse, BookingUpdateStatus
from app.db.models.slot_model import Slot
from app.db.models.user_model import User
from app.db.models.service_model import Service, ServiceCategory
from .transaction import create_transaction
from datetime import datetime
from fastapi.responses import JSONResponse
import traceback

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.patch("/{booking_id}", response_model=BookingResponse)
def update_booking_status(booking_id: int, update: BookingUpdateStatus, db: Session = Depends(get_db)):
    try:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Booking not found"}
            )

        for key, value in update.dict(exclude_unset=True).items():
            setattr(booking, key, value)
        db.commit()
        db.refresh(booking)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Booking updated successfully", "booking": booking.__dict__}
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in update_booking_status:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )

