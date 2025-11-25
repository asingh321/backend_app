# app/routers/user_stats.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone, date
from app.db.database import get_db
from app.db.models.user_model import User

router = APIRouter(prefix="/user", tags=["User"])

@router.get("/user-count")
def user_stats(
    filter: str = Query("today", enum=["today", "month", "year"]),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc)
    start_date = None

    if filter == "today":
        start_date = date.today()
    elif filter == "month":
        start_date = date.today().replace(day=1)  # 1st day of month
    elif filter == "year":
        start_date = date.today().replace(month=1, day=1)  # 1st Jan

    query = db.query(User).filter_by(user_status="user", is_active=True, is_deleted=False)
    if start_date:
        query = query.filter(User.created_at >= start_date)

    count = query.count()

    return {
        "status_code": 200,
        "filter": filter,
        "count": count
    }
