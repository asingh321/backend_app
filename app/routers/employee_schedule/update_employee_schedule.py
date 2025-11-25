from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.db.schemas.employee_schedule_schemas import EmployeeScheduleUpdate, EmployeeScheduleOut
from app.core.dependencies import get_current_user
from app.db.models.user_model import User
import traceback

router = APIRouter(
    prefix="/schedules",
    tags=["Employee Schedule"]
)

@router.put("/{schedule_id}", response_model=EmployeeScheduleOut)
def update_employee_schedule(
    schedule_id: int,
    schedule: EmployeeScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ✅ secure endpoint
):
    try:
        obj = db.query(EmployeeSchedule).filter(EmployeeSchedule.id == schedule_id).first()
        if not obj:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Schedule not found"}
            )

        for field, value in schedule.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)

        db.commit()
        db.refresh(obj)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Schedule updated successfully",
                "schedule": EmployeeScheduleOut.from_orm(obj).dict()
            }
        )

    except Exception as e:
        print("❌ Exception in update_schedule:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
