from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session, joinedload
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.user_model import User
from app.core.dependencies import get_current_user
import traceback

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/user_list")
def get_user_list(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ✅ secure endpoint
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search by first_name or email"),
    sort_by: str = Query(
        "id", description="Column to sort by (id, first_name, email, user_status)"
    ),
    sort_order: str = Query("asc", description="Sort order: asc or desc"),
):
    try:

        if current_user.user_status != "employee":
            return JSONResponse(
                status_code=status.status.HTTP_403_FORBIDDEN,
                content={
                    "status_code": 403,
                    "message": "You do not have permission to access this resource",
                },
            )
        # preload membership and location to avoid N+1 problem
        query = (
            db.query(User)
            .options(
                joinedload(User.memberships),
                joinedload(User.location),  # 👈 assuming relationship: User.location
            )
            .filter(User.user_status == "user")
        )

        # 🔍 Apply search
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (User.first_name.ilike(search_pattern))
                | (User.email.ilike(search_pattern))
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
        users = query.offset((page - 1) * per_page).limit(per_page).all()

        # ✅ Serialize
        users_data = []
        for u in users:
            users_data.append(
                {
                    "id": u.id,
                    "first_name": u.first_name,
                    "last_name": u.last_name,
                    "email": u.email,
                    "phone": u.phone,
                    "gender": u.gender,
                    "dob": u.dob.isoformat() if u.dob else None,
                    "date": str(u.created_at.date()) if u.created_at else None,
                    "status": u.user_status,
                    "membership": (
                        {
                            "id": u.memberships.id,
                            "membership_type": u.memberships.membership_type,
                        }
                        if u.memberships
                        else None
                    ),
                    "location": (
                        {
                            "id": u.location.id,
                            "city": u.location.city,
                            "state": u.location.state,
                            "country": u.location.country,
                        }
                        if u.location
                        else None
                    ),
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Users retrieved successfully",
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
                "users": users_data,
            },
        )

    except Exception as e:
        print("❌ Exception in list_users:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e),
            },
        )
