from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.responses import JSONResponse
import traceback

from app.db.database import get_db
from app.db.models import membership_model
from app.db.schemas import membership_schemas

router = APIRouter(prefix="/memberships", tags=["Memberships"])


@router.get("/", response_model=List[membership_schemas.MembershipOut])
def get_all_memberships(db: Session = Depends(get_db)):
    try:
        memberships = db.query(membership_model.Membership).all()
        if not memberships:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "No memberships found", "memberships": []}
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Memberships retrieved successfully",
                "memberships": [
                    membership_schemas.MembershipOut.model_validate(m).model_dump()
                    for m in memberships
                ]
            }
        )
    except Exception as e:
        print("❌ Exception in get_all_memberships:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
