from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
import traceback
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.holiday_model import Holiday
from app.db.schemas.holiday_schemas import HolidayCreate, HolidayUpdate, HolidayResponse
from typing import List

router = APIRouter(prefix="/holidays", tags=["Holiday"])

@router.post("/", response_model=HolidayResponse)
def create_holiday(payload: HolidayCreate, db: Session = Depends(get_db)):

    try:
        # Check duplicate
        exists = db.query(Holiday).filter_by(
            date=payload.date,
            location_id=payload.location_id,
            is_active=True
        ).first()

        if exists:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                content={"status_code": 400, "message": "Bad Request",
                         "error": "A holiday already exists for this date & location."}
            )
           
        holiday = Holiday(
            title=payload.title,
            date=payload.date,
            reason=payload.reason,
            location_id=payload.location_id,
        )
        db.add(holiday)
        db.commit()
        db.refresh(holiday)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Holiday created successfully",
                "data": HolidayResponse.from_orm(holiday).dict()
            }
        )

    except Exception as e:
        print("❌ Exception in create_location:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
