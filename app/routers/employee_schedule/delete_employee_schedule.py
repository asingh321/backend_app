from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.employee_schedule_model import EmployeeSchedule
from app.core.dependencies import get_current_user
from app.db.models.user_model import User
import traceback

router = APIRouter(
    prefix="/schedules",
    tags=["Employee Schedule"]
)

@router.delete("/{schedule_id}")
def delete_employee_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ✅ secure endpoint
):
    try:
        schedule = db.query(EmployeeSchedule).filter(EmployeeSchedule.id == schedule_id).first()
        if not schedule:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Schedule not found"}
            )

        db.delete(schedule)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Schedule deleted successfully"}
        )

    except Exception as e:
        print("❌ Exception in delete_schedule:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
