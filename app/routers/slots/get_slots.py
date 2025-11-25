
from typing import List, Optional
from app.db.models.holiday_model import Holiday
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date

from app.db.database import get_db
from app.db.models.service_model import Service
from app.db.models.location_model import Location
from app.db.models.slot_model import Slot
from datetime import date, timedelta
from fastapi.responses import JSONResponse
import traceback
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.models.employee_service_model import EmployeeService
from app.db.models.user_model import User


router = APIRouter(prefix="/slots", tags=["Slots"])


# @router.get("/by-service-location")
# def get_slots_by_service_location(
#     service_ids: List[int] = Query(..., description="List of service IDs"),
#     location_id: int = Query(..., description="User's location ID"),
#     slot_date: Optional[date] = Query(None, description="Date to filter slots"),
#     employee_id: Optional[int] = Query(None, description="Employee ID to filter slots"),
#     db: Session = Depends(get_db)
# ):
#     try:
#         today = date.today()
#         tomorrow = today + timedelta(days=1)

#         # Validate location
#         location = db.query(Location).filter(Location.id == location_id).first()
#         if not location:
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={"status_code": 404, "message": "Location not found", "slots": []}
#             )

#         # Validate services
#         services = db.query(Service).filter(Service.id.in_(service_ids)).all()
#         if not services or len(services) != len(service_ids):
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={"status_code": 404, "message": "One or more services not found", "slots": []}
#             )

#         # Base query
#         query = db.query(Slot).filter(
#             Slot.service_id.in_(service_ids),
#             Slot.location_id == location_id,
#             Slot.is_booked == False
#         )

#         if employee_id:
#             query = query.filter(Slot.employee_id == employee_id)

#         if slot_date:
#             # ✅ Explicit date filter
#             query = query.filter(Slot.date == slot_date)
#         else:
#             # ✅ Default → today and tomorrow
#             query = query.filter(Slot.date.between(today, tomorrow))

#         slots = query.order_by(Slot.date, Slot.start_time).all()

#         # ❌ Remove conflicting room bookings
#         available_slots = []
#         for s in slots:
#             conflict = db.query(Slot).filter(
#                 Slot.room_id == s.room_id,
#                 Slot.date == s.date,
#                 Slot.is_booked == True,
#                 Slot.start_time < s.end_time,
#                 Slot.end_time > s.start_time
#             ).first()
#             if not conflict:
#                 available_slots.append(s)

#         # Deduplicate
#         unique_slots = {}
#         for s in available_slots:
#             key = (s.start_time, s.end_time, s.room_id, s.date, s.service_id, s.location_id)
#             if key not in unique_slots:
#                 unique_slots[key] = s

#         result = [
#             {
#                 "slot_id": s.id,
#                 "service_id": s.service_id,
#                 "location_id": s.location_id,
#                 "employee_id": s.employee_id,
#                 "start_time": s.start_time.strftime("%H:%M:%S") if s.start_time else None,
#                 "end_time": s.end_time.strftime("%H:%M:%S") if s.end_time else None,
#                 "is_booked": s.is_booked,
#                 "room_id": s.room_id,
#                 "date": s.date.isoformat() if s.date else None
#             }
#             for s in unique_slots.values()
#         ]

#         return JSONResponse(
#             status_code=status.HTTP_200_OK,
#             content={"status_code": 200, "message": "Slots retrieved successfully", "slots": result}
#         )

#     except Exception as e:
#         print("❌ Exception in get_slots_by_service_location:", str(e))
#         print(traceback.format_exc())
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             content={"status_code": 500, "message": "Internal Server Error", "error": str(e), "slots": []}
#         )




@router.get("/by-service-location")
def get_slots_by_service_location(
    service_ids: List[int] = Query(..., description="List of service IDs"),
    location_id: int = Query(..., description="User's location ID"),
    slot_date: Optional[date] = Query(None, description="Date to filter slots"),
    db: Session = Depends(get_db)
):
    try:
        today = date.today()
        tomorrow = today + timedelta(days=1)

        is_holiday = db.query(Holiday).filter_by(date=slot_date).first()

        if is_holiday:
            return JSONResponse(
                status_code=200,
                content={
                    "status_code": 200,
                    "message": f"Our facility will remain closed on {slot_date} due to a scheduled holiday. Kindly select a different date.",
                    "slots": []
                }
            )
                    

        # Validate location
        location = db.query(Location).filter(Location.id == location_id).first()
        if not location:
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "Location not found", "slots": []}
            )

        # Validate services
        services = db.query(Service).filter(Service.id.in_(service_ids)).all()
        if not services or len(services) != len(service_ids):
            return JSONResponse(
                status_code=404,
                content={"status_code": 404, "message": "One or more services not found", "slots": []}
            )

        # Base slot query
        query = db.query(Slot).filter(
            Slot.service_id.in_(service_ids),
            Slot.location_id == location_id,
            Slot.is_booked == False
        )

        if slot_date:
            query = query.filter(Slot.date == slot_date)
        else:
            query = query.filter(Slot.date.between(today, tomorrow))

        slots = query.order_by(Slot.date, Slot.start_time).all()
        available_slots = []

        for s in slots:
            # find employees at this location who can perform service
            employees = (
                db.query(User)
                .join(EmployeeService, EmployeeService.employee_id == User.id)
                .filter(
                    User.user_status == "employee",
                    User.is_active == True,
                    User.location_id == s.location_id,
                    EmployeeService.service_id == s.service_id,
                )
                .all()
            )

            matching_employees = []
            for emp in employees:
                # Check employee schedule for this date
                schedules = db.query(EmployeeSchedule).filter(
                    EmployeeSchedule.employee_id == emp.id
                ).all()

                for sch in schedules:
                    # Handle recurring
                    if sch.is_recurring and sch.day_of_week.lower() == s.date.strftime("%A").lower():
                        if sch.start_time <= s.start_time and sch.end_time >= s.end_time:
                            matching_employees.append(emp.id)
                            break
                    # Handle date range
                    elif sch.start_date and sch.end_date:
                        if sch.start_date <= s.date <= sch.end_date:
                            if sch.start_time <= s.start_time and sch.end_time >= s.end_time:
                                matching_employees.append(emp.id)
                                break

            if matching_employees:
                available_slots.append({
                    "slot_id": s.id,
                    "service_id": s.service_id,
                    "location_id": s.location_id,
                    "employee_ids": matching_employees,   # 🔹 may be multiple employees
                    "start_time": s.start_time.strftime("%H:%M:%S"),
                    "end_time": s.end_time.strftime("%H:%M:%S"),
                    "is_booked": s.is_booked,
                    "room_id": s.room_id,
                    "date": s.date.isoformat()
                })
                print(f"Slot {s.id} on {s.date}: employees={ [emp.id for emp in employees] }, matching={matching_employees}")


        
        return JSONResponse(
            status_code=200,
            content={
                "status_code": 200,
                "message": "Slots retrieved successfully",
                "slots": available_slots
            }
        )

    except Exception as e:
        print("❌ Exception in get_slots_by_service_location:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e), "slots": []}
        )
