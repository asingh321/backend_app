from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from fastapi.encoders import jsonable_encoder
from datetime import datetime, date

from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.employee_service_model import EmployeeService
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.schemas.employee_schemas import EmployeeCreate

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("/")
async def create_employee(emp: EmployeeCreate, db: Session = Depends(get_db)):
    try:
        # 🔍 Check duplicates
        if db.query(User).filter(User.phone == emp.phone).first():
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                                content={"status_code": 400, "message": "Phone number already exists"})
        if db.query(User).filter(User.email == emp.email).first():
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                                content={"status_code": 400, "message": "Email already exists"})

        # 📅 Parse DOB if provided
        dob_value = None
        if emp.dob:
            if isinstance(emp.dob, str):
                dob_value = datetime.strptime(emp.dob, "%Y-%m-%d").date()
            elif isinstance(emp.dob, date):
                dob_value = emp.dob
        
        

        # 📝 Create base user
        data = emp.model_dump(exclude={"services", "schedules"})
        data["user_status"] = "employee"
        
        if dob_value:
            data["dob"] = dob_value  # ✅ ensure correct type
        employee = User(**data)
        db.add(employee)
        db.commit()
        db.refresh(employee)

        # ➕ Insert services
        for svc in emp.services:
            db.add(EmployeeService(
                employee_id=employee.id,
                service_id=svc.service_id,
                charges=svc.charges
            ))

        # ➕ Insert schedules
        for sch in emp.schedules:
            db.add(EmployeeSchedule(
                employee_id=employee.id,
                start_date=sch.start_date,
                end_date=sch.end_date,
                day_of_week=sch.day_of_week,
                start_time=sch.start_time,
                end_time=sch.end_time,
                shift_type=sch.shift_type,
                is_recurring=sch.is_recurring
            ))

        db.commit()

        # 🔄 Fetch with relations
        employee_data = jsonable_encoder(db.query(User).filter(User.id == employee.id).first())
        services = db.query(EmployeeService).filter(EmployeeService.employee_id == employee.id).all()
        schedules = db.query(EmployeeSchedule).filter(EmployeeSchedule.employee_id == employee.id).all()

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Employee created successfully",
                "employee": employee_data,
                "services": jsonable_encoder(services),
                "schedules": jsonable_encoder(schedules)
            }
        )

    except Exception as e:
        print("❌ Exception in create_employee:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
