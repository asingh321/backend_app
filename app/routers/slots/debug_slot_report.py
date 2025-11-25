import traceback
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from sqlalchemy import and_
from app.db.database import get_db
from app.db.models.location_model import Location
from app.db.models.service_model import Service
from app.db.models.slot_model import Slot
from app.db.models.location_room_model import Room, RoomService
from app.db.models.user_model import User
from app.db.models.employee_service_model import EmployeeService
from app.db.models.employee_schedule_model import EmployeeSchedule


router = APIRouter(prefix="/slots", tags=["Slots"])


@router.get("/slots/{target_date}")
def debug_slots(target_date: str, db: Session = Depends(get_db)):
    """
    🔍 Deep diagnostic for missing slot generation or invalid slot configuration.
    Reports missing rooms, employees, or scheduling conflicts for a given date.
    """

    report = {
        "date": target_date,
        "locations_checked": 0,
        "slots_found": 0,
        "errors": [],
        "tracebacks": [],
        "details": []
    }

    try:
        target = date.fromisoformat(target_date)
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD"}

    try:
        locations = db.query(Location).all()
        if not locations:
            return {"error": "No locations found in database"}

        for loc in locations:
            loc_result = {
                "location_id": loc.id,
                "location_name": loc.name,
                "services": [],
                "issues": []
            }
            report["locations_checked"] += 1

            try:
                services = db.query(Service).filter(Service.location_id == loc.id).all()
                if not services:
                    loc_result["issues"].append("❌ No services found for this location.")
                    report["details"].append(loc_result)
                    continue

                for svc in services:
                    svc_info = {
                        "service_id": svc.id,
                        "service_name": svc.name,
                        "slots": [],
                        "issues": []
                    }

                    # 🧩 Check linked rooms (via RoomService)
                    room_links = db.query(RoomService).filter(RoomService.service_id == svc.id).all()
                    if not room_links:
                        svc_info["issues"].append("❌ No room linked to this service.")
                    else:
                        room_ids = [r.room_id for r in room_links]
                        rooms = db.query(Room).filter(Room.id.in_(room_ids)).all()
                        if not rooms:
                            svc_info["issues"].append("❌ Linked rooms not found in database.")

                    # 🧩 Find employees linked to this service
                    employees = (
                        db.query(User)
                        .join(EmployeeService, EmployeeService.employee_id == User.id)
                        .filter(
                            User.user_status == "employee",
                            User.is_active == True,
                            User.location_id == loc.id,
                            EmployeeService.service_id == svc.id,
                        )
                        .all()
                    )
                    if not employees:
                        svc_info["issues"].append("❌ No employees available for this service.")
                        loc_result["services"].append(svc_info)
                        continue

                    # 🕐 Check for generated slots
                    slots = db.query(Slot).filter(
                        and_(
                            Slot.service_id == svc.id,
                            Slot.location_id == loc.id,
                            Slot.date == target
                        )
                    ).order_by(Slot.start_time).all()

                    if not slots:
                        svc_info["issues"].append(f"❌ No slots generated for {svc.name} on {target}")
                        loc_result["services"].append(svc_info)
                        continue

                    report["slots_found"] += len(slots)

                    for s in slots:
                        slot_info = {
                            "slot_id": s.id,
                            "start_time": str(s.start_time),
                            "end_time": str(s.end_time),
                            "issues": []
                        }

                        # 🧠 Match employee schedules for this slot
                        matching = (
                            db.query(EmployeeSchedule)
                            .join(User, User.id == EmployeeSchedule.employee_id)
                            .filter(
                                User.location_id == loc.id,
                                EmployeeSchedule.employee_id.in_([e.id for e in employees]),
                                EmployeeSchedule.start_time <= s.start_time,
                                EmployeeSchedule.end_time >= s.end_time,
                                
                            )
                            .count()
                        )

                        if matching == 0:
                            slot_info["issues"].append("❌ No employee schedule matches this slot.")
                        else:
                            slot_info["issues"].append("✅ Slot valid and covered by employee schedule.")

                        svc_info["slots"].append(slot_info)

                    loc_result["services"].append(svc_info)

            except Exception as e:
                tb = traceback.format_exc()
                loc_result["issues"].append(f"⚠️ Exception while processing location {loc.id}: {str(e)}")
                report["tracebacks"].append(tb)

            report["details"].append(loc_result)

    except Exception as e:
        tb = traceback.format_exc()
        report["errors"].append(f"🔥 Top-level error: {str(e)}")
        report["tracebacks"].append(tb)

    return report
