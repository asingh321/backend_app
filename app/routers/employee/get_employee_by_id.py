from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from fastapi.encoders import jsonable_encoder

from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.employee_service_model import EmployeeService
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.schemas.employee_schemas import EmployeeCreate, EmployeeUpdate
from app.db.models.service_model import Service

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.get("/{emp_id}")
def get_employee_by_id(emp_id: int, db: Session = Depends(get_db)):
    try:
        emp = db.query(User).filter(User.id == emp_id, User.user_status == "employee").first()
        if not emp:
            return {
                "status_code": 404,
                "message": "Employee not found"
            }

        
         # Join EmployeeService with Service to get names
        services = (
            db.query(EmployeeService, Service.name.label("service_name"))
            .join(Service, EmployeeService.service_id == Service.id)
            .filter(EmployeeService.employee_id == emp_id)
            .all()
        )

        # Convert to list of dicts
        services_data = [
            {
                "id": svc.EmployeeService.id,
                "employee_id": svc.EmployeeService.employee_id,
                "service_id": svc.EmployeeService.service_id,
                "service_name": svc.service_name,
                "charges": svc.EmployeeService.charges,
                "created_at": svc.EmployeeService.created_at,
                "updated_at": svc.EmployeeService.updated_at,
                
            }
            for svc in services
        ]
        schedules = db.query(EmployeeSchedule).filter(EmployeeSchedule.employee_id == emp_id).all()

        return {
            "status_code": 200,
            "message": "Employee retrieved successfully",
            "employee": jsonable_encoder(emp),
            "services": jsonable_encoder(services_data),
            "schedules": jsonable_encoder(schedules)
        }

    except Exception as e:
        print("❌ Exception in get_employee:", str(e))
        print(traceback.format_exc())
        return {
            "status_code": 500,
            "message": "Internal Server Error",
            "error": str(e)
        }

