from fastapi import APIRouter, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from fastapi.encoders import jsonable_encoder

from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.employee_service_model import EmployeeService
from app.db.models.employee_schedule_model import EmployeeSchedule

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.get("/")
def employee_list(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search by employee name or email"),
    sort_by: str = Query("id", description="Sort column (id, first_name, email, user_status)"),
    sort_order: str = Query("asc", description="Sort order: asc or desc"),
):
    try:
        query = db.query(User).filter(User.user_status == "employee")

        # 🔍 Search filter
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (User.first_name.ilike(search_pattern)) |
                (User.email.ilike(search_pattern))
            )

        # 📊 Sorting
        if sort_by not in ["id", "first_name", "email", "user_status"]:
            sort_by = "id"
        sort_column = getattr(User, sort_by)
        if sort_order == "desc":
            sort_column = sort_column.desc()
        query = query.order_by(sort_column)

        # 📑 Pagination
        total = query.count()
        employees = query.offset((page - 1) * per_page).limit(per_page).all()

        results = []
        for emp in employees:
            schedules = db.query(EmployeeSchedule).filter(EmployeeSchedule.employee_id == emp.id).all()
            services = db.query(EmployeeService).filter(EmployeeService.employee_id == emp.id).all()


            results.append({
                "employee": jsonable_encoder(emp),
                "schedules": jsonable_encoder(schedules),
                "services": jsonable_encoder(services)
            })

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Employees retrieved successfully",
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
                "employees": results
            }
        )

    except Exception as e:
        print("❌ Exception in list_employees:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
