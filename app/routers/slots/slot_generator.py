from fastapi import APIRouter, Depends
from datetime import datetime, timedelta,time
from sqlalchemy.orm import Session
from app.db.models.user_model import User
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.models.employee_service_model import EmployeeService
from app.db.models.service_model import Service
from app.db.models.location_time_model import locationTime
from app.db.models.location_room_model import RoomService
from app.db.models.slot_model import Slot
from app.db.database import get_db


router = APIRouter(prefix="/generate-slots", tags=["Slots"])

@router.post("/generate")
def generate_all_slots(db: Session = Depends(get_db)):
    today = datetime.today().date()
    days_ahead = 30  # or 90 for 3 months

    try:
        services = db.query(Service).filter(Service.is_active == True).all()

        for service in services:
            # All active location times for this service's location
            loc_times = db.query(locationTime).filter(
                locationTime.location_id == service.location_id,
                locationTime.is_available == True,
                locationTime.is_holiday == False
            ).all()

            # All rooms assigned to this service
            service_rooms = service.rooms
            if not service_rooms:
                continue

            for day_offset in range(days_ahead):
                day_date = today + timedelta(days=day_offset)
                day_name = day_date.strftime("%A")

                # Find location availability for this day
                loc_day = next(
                    (l for l in loc_times if l.day_of_week.strip().lower() == day_name.lower()),
                    None
                )
                if not loc_day:
                    continue

                # Overlapping time (just location's time since no employees)
                start_time = loc_day.start_time
                end_time = loc_day.end_time
                if start_time >= end_time:
                    continue

                service_duration = timedelta(minutes=service.duration_minutes)
                buffer_time = timedelta(minutes=service.prep_minutes + service.cleanup_minutes)

                slot_start = datetime.combine(day_date, start_time)
                slot_end = datetime.combine(day_date, end_time)

                room_index = 0

                while slot_start + service_duration <= slot_end:
                    room = service_rooms[room_index % len(service_rooms)]
                    room_index += 1

                    existing_slot = db.query(Slot).filter(
                        Slot.service_id == service.id,
                        Slot.location_id == service.location_id,
                        Slot.room_id == room.id,
                        Slot.date == day_date,
                        Slot.start_time == slot_start.time(),
                        Slot.end_time == (slot_start + service_duration).time()
                    ).first()

                    if not existing_slot:
                        new_slot = Slot(
                            service_id=service.id,
                            location_id=service.location_id,
                            room_id=room.id,
                            date=day_date,
                            start_time=slot_start.time(),
                            end_time=(slot_start + service_duration).time(),
                            is_booked=False
                        )
                        db.add(new_slot)

                    slot_start += service_duration + buffer_time

        db.commit()
        return {"message": f"Slots generated successfully for {days_ahead} days", "http_status": 200}

    except Exception as e:
        db.rollback()
        return {"message": f"Error generating slots: {str(e)}", "http_status": 500}



@router.get("/slots")
def get_all_slots(db: Session = Depends(get_db)):
    slots = db.query(Slot).all()
    if not slots:
        return {"message": "No slots found", "http_status": 404}
    return {"slots": slots, "http_status": 200} 