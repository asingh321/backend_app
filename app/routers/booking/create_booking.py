import random
from datetime import datetime
import traceback
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.database import get_db
from app.db.models.booking_model import Booking
from app.db.models.slot_model import Slot
from app.db.models.user_model import User
from app.db.models.service_model import Service
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.schemas.booking_schemas import BookingCreate, BookingResponse
from app.routers.booking.transaction import create_transaction
from app.services.twilio_helper import send_sms, send_whatsapp

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(booking_data: BookingCreate, db: Session = Depends(get_db)):
    try:
        # 1️⃣ Validate slot
        slot = db.query(Slot).filter(Slot.id == booking_data.slot_id).first()
        if not slot:
            return JSONResponse(status_code=404, content={"status_code": 404, "message": "Slot not found"})
        if slot.is_booked:
            return JSONResponse(status_code=400, content={"status_code": 400, "message": "Sorry, slot already booked"})

        # 2️⃣ Validate user & service
        user = db.query(User).filter(User.id == booking_data.user_id).first()
        if not user:
            return JSONResponse(status_code=404, content={"status_code": 404, "message": "User not found"})

        # already_booked = db.query(Booking).filter(
        #     Booking.user_id == booking_data.user_id,
        #     Booking.is_deleted == False,
        #     func.date(Booking.created_at) >= datetime.today().date(),
        #     Booking.service_id == booking_data.service_id,
        # ).first()

        # if already_booked:
        #     return JSONResponse(status_code=400, content={"status_code": 400, "message": "You can book this service only once"})

        service = db.query(Service).filter(Service.id == booking_data.service_id).first()
        if not service:
            return JSONResponse(status_code=404, content={"status_code": 404, "message": "Service not found"})

        # 3️⃣ Determine employee
        if booking_data.employee_id:
            chosen_employee_id = booking_data.employee_id
        else:
            employee_ids_to_check = booking_data.slot_employee_ids or [
                s.employee_id for s in db.query(EmployeeSchedule).filter(
                    EmployeeSchedule.start_time <= slot.start_time,
                    EmployeeSchedule.end_time >= slot.end_time,
                ).all()
            ]

            if not employee_ids_to_check:
                return JSONResponse(
                    status_code=400,
                    content={"status_code": 400, "message": "No employees assigned to this slot"}
                )

            available_employees = []
            for emp_id in employee_ids_to_check:
                schedule = db.query(EmployeeSchedule).filter(
                    EmployeeSchedule.employee_id == emp_id,
                    EmployeeSchedule.start_time <= slot.start_time,
                    EmployeeSchedule.end_time >= slot.end_time,
                ).first()
                if schedule:
                    available_employees.append(emp_id)

            if not available_employees:
                return JSONResponse(
                    status_code=400,
                    content={"status_code": 400, "message": "No available employees for this slot"}
                )

            chosen_employee_id = random.choice(available_employees)

        # 4️⃣ Determine amount (membership or guest)
        amount = service.price if user.memberships_id else service.guest_price

        # 5️⃣ Mark slot as booked
        slot.is_booked = True
        db.add(slot)

        # 6️⃣ Create booking
        new_booking = Booking(
            **booking_data.dict(exclude={"employee_id", "slot_employee_ids"}),
            employee_id=chosen_employee_id
        )
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        # 7️⃣ Create linked transaction
        response = create_transaction(
            db=db,
            booking_id=new_booking.id,
            user_id=new_booking.user_id,
            amount=amount,  # ✅ Fixed amount reference
            service_id=new_booking.service_id,
            currency="$"
        )

        # 8️⃣ Build response
        booking_response = BookingResponse.from_orm(new_booking).dict()

        # 9️⃣ Send notifications (SMS/WhatsApp) by commenting out for now

        # send_sms(
        #     to_number=user.phone,
        #     message=f"Your booking for {service.name} on {slot.start_time.strftime('%Y-%m-%d %H:%M')} is confirmed. Thank you!"
        # )

        # send_whatsapp(
        #     to_number=user.phone,
        #     message=f"Your booking for {service.name} on {slot.start_time.strftime('%Y-%m-%d %H:%M')} is confirmed. Thank you!"
        # )

        return JSONResponse(
            status_code=201,
            content={
                "status_code": 201,
                "message": "Booking created successfully",
                "employee_id": chosen_employee_id,
                "booking": booking_response,
            }
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in create_booking:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
