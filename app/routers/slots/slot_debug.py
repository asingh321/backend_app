import traceback
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.db.database import get_db
from app.db.models.slot_model import Slot
from app.db.models.user_model import User
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.models.employee_service_model import EmployeeService
from app.db.models.location_room_model import Room
from app.db.models.service_model import Service

router = APIRouter(prefix="/slots", tags=["Slots"])

@router.get("/{date}")
def debug_slots_for_date(date: str, db: Session = Depends(get_db)):
    """
    Debug slot generation and availability for a given date.
    Shows detailed reasons why slots might not exist or be invalid.
    Example: /debug/slots/2025-10-26
    """
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD"}

    report = {"date": str(target_date), "slots_found": 0, "issues": []}

    try:
        # 🔹 1. Check if any slots exist for that date
        slots = db.query(Slot).filter(Slot.date == target_date).all()
        if not slots:
            report["issues"].append("❌ No slots generated for this date.")
            return report

        report["slots_found"] = len(slots)

        for slot in slots:
            slot_info = {
                "slot_id": slot.id,
                "location_id": slot.location_id,
                "service_id": slot.service_id,
                "start_time": str(slot.start_time),
                "end_time": str(slot.end_time),
                "issues": [],
                "trace": "",
            }

            try:
                # 🔹 2. Check service and room
                service = db.query(Service).filter(Service.id == slot.service_id).first()
                if not service:
                    slot_info["issues"].append("❌ Service not found for this slot.")
                else:
                    # Some Service models may not have room_id (depends on your relationship)
                    room = None
                    if hasattr(service, "room_id") and service.room_id:
                        room = db.query(Room).filter(Room.id == service.room_id).first()
                    elif hasattr(service, "rooms"):
                        room = service.rooms[0] if service.rooms else None

                    if not room:
                        slot_info["issues"].append("❌ No room linked to this service.")

                # 🔹 3. Check employees for this service/location
                employees = (
                    db.query(User)
                    .join(EmployeeService, EmployeeService.employee_id == User.id)
                    .filter(
                        User.user_status == "employee",
                        User.is_active == True,
                        User.location_id == slot.location_id,
                        EmployeeService.service_id == slot.service_id,
                    )
                    .all()
                )
                if not employees:
                    slot_info["issues"].append("❌ No employees found for this service/location.")

                # 🔹 4. Check if employee schedules match the slot timing
                matching_employees = []
                for emp in employees:
                    schedules = (
                        db.query(EmployeeSchedule)
                        .filter(EmployeeSchedule.employee_id == emp.id)
                        .all()
                    )

                    for sch in schedules:
                        # recurring weekly
                        if sch.is_recurring and sch.day_of_week and sch.day_of_week.lower() == target_date.strftime("%A").lower():
                            if sch.start_time <= slot.start_time and sch.end_time >= slot.end_time:
                                matching_employees.append(emp.id)
                                break
                        # specific date range
                        elif sch.start_date and sch.end_date:
                            if sch.start_date <= target_date <= sch.end_date:
                                if sch.start_time <= slot.start_time and sch.end_time >= slot.end_time:
                                    matching_employees.append(emp.id)
                                    break

                if not matching_employees:
                    slot_info["issues"].append("❌ No employee schedules match this slot.")

                if not slot_info["issues"]:
                    slot_info["issues"].append("✅ Slot fully valid.")

            except Exception as slot_error:
                slot_info["issues"].append("🔥 Slot processing failed.")
                slot_info["trace"] = traceback.format_exc()

            report["issues"].append(slot_info)

        return report

    except Exception as e:
        # Return global-level error with traceback
        return {
            "error": "Internal server error while debugging slots",
            "details": str(e),
            "traceback": traceback.format_exc(),
        }
