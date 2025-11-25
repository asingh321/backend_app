from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback

from app.db.database import get_db
from app.db.models.holiday_model import Holiday
from app.db.schemas.holiday_schemas import HolidayResponse
from typing import List

router = APIRouter(prefix="/holidays", tags=["Holiday"])

@router.get("/")
def get_all_holidays(db: Session = Depends(get_db)):
    try:
        holidays = db.query(Holiday).filter(Holiday.is_active == True).all()

        if not holidays:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "No active holidays found",
                    "data": []
                }
            )

        # Convert ORM → Pydantic → JSON-safe dict
        holiday_list = [HolidayResponse.from_orm(h).model_dump() for h in holidays]

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Holidays retrieved successfully",
                "data": holiday_list
            }
        )

    except Exception as e:
        print("❌ Error:", e)
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
