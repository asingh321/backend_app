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

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.delete("/{emp_id}")
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    try:
        emp = db.query(User).filter(User.id == emp_id, User.user_status == "employee").first()
        if not emp:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Employee not found"}
            )

        db.query(EmployeeService).filter(EmployeeService.employee_id == emp_id).delete()
        db.query(EmployeeSchedule).filter(EmployeeSchedule.employee_id == emp_id).delete()
        db.delete(emp)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Employee deleted successfully"}
        )

    except Exception as e:
        print("❌ Exception in delete_employee:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
