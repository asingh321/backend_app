from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.service_model import Service
from app.db.models.transaction_model import Transaction
from datetime import datetime
import traceback

router = APIRouter(prefix="/Frontdesk", tags=["Frontdesk"])

@router.post("/mark-attendance/{booking_id}")
def mark_attendance(
    booking_id: int,
    is_present: bool,
    is_late: bool = False,
    db: Session = Depends(get_db)
):
    """
    Mark a booking as present or absent/late.
    - If present → create normal transaction
    - If absent/late → create late fee transaction
    """
    try:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "Booking not found"}
            )

        # Update booking attendance
        booking.is_present = is_present
        booking.status = "completed" if is_present else "cancelled"
        db.add(booking)
        db.commit()
        db.refresh(booking)

        # Determine amount for transaction
        service = db.query(Service).filter(Service.id == booking.service_id).first()
        amount = service.price if service else 0

        # Late fee example: 20% of service price
        if not is_present or is_late:
            amount = amount * 0.2
            description = f"Late fee for {service.name if service else 'service'}"
        else:
            description = f"Payment for {service.name if service else 'service'}"

        # Create transaction
        transaction = Transaction(
            booking_id=booking.id,
            user_id=booking.user_id,
            amount=amount,
            description=description,
            created_at=datetime.now()
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)

        return JSONResponse(
            status_code=200,
            content={
                "status_code": 200,
                "message": "Attendance marked successfully",
                "booking_id": booking.id,
                "is_present": booking.is_present,
                "transaction": {
                    "id": transaction.id,
                    "amount": transaction.amount,
                    "description": transaction.description,
                    "created_at": transaction.created_at.strftime("%Y-%m-%d %H:%M:%S")
                }
            }
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in mark_attendance:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
