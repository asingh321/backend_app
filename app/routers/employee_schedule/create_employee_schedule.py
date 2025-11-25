from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.schemas.employee_schedule_schemas import EmployeeScheduleCreate, EmployeeScheduleOut
from app.core.dependencies import get_current_user
from app.db.models.user_model import User
import traceback

router = APIRouter(
    prefix="/schedules",
    tags=["Employee Schedule"]
)

@router.post("/", response_model=EmployeeScheduleOut, status_code=status.HTTP_201_CREATED)
def create_employee_schedule(
    schedule: EmployeeScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ✅ secure endpoint
):
    try:
        # Create schedule instance
        obj = EmployeeSchedule(**schedule.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Schedule created successfully",
                "schedule": EmployeeScheduleOut.from_orm(obj).dict()
            }
        )

    except Exception as e:
        print("❌ Exception in create_schedule:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
