from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from fastapi.responses import JSONResponse
import traceback

from app.db.database import get_db
from app.db.models import membership_model
from app.db.schemas import membership_schemas

router = APIRouter(prefix="/memberships", tags=["Memberships"])


@router.delete("/{membership_id}")
def delete_membership(membership_id: int, db: Session = Depends(get_db)):
    try:
        membership = db.query(membership_model.Membership).filter(
            membership_model.Membership.id == membership_id
        ).first()
        if not membership:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Membership not found"}
            )

        db.delete(membership)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Membership deleted successfully"}
        )
    except Exception as e:
        print("❌ Exception in delete_membership:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
