from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
import traceback

from app.db.database import get_db
from app.db.models import membership_model
from app.db.schemas import membership_schemas

router = APIRouter(prefix="/memberships", tags=["Memberships"])


@router.post("/", response_model=membership_schemas.MembershipOut)
def create_membership(data: membership_schemas.MembershipCreate, db: Session = Depends(get_db)):
    try:
        membership = membership_model.Membership(**data.model_dump())
        db.add(membership)
        db.commit()
        db.refresh(membership)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Membership created successfully",
                "membership": membership_schemas.MembershipOut.model_validate(membership).model_dump()
            }
        )
    except Exception as e:
        print("❌ Exception in create_membership:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )