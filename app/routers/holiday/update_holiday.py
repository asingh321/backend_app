from fastapi import APIRouter, Depends, HTTPException,status
from fastapi.responses import JSONResponse
import traceback
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.holiday_model import Holiday
from app.db.schemas.holiday_schemas import HolidayCreate, HolidayUpdate, HolidayResponse
from typing import List

router = APIRouter(prefix="/holidays", tags=["Holiday"])

@router.put("/{holiday_id}", response_model=HolidayResponse)
def update_holiday(holiday_id: int, payload: HolidayUpdate, db: Session = Depends(get_db)):

    try:

        holiday = db.query(Holiday).filter(Holiday.id == holiday_id).first()

        if not holiday:
            return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Not Found",
                         "error": "Holiday not found"}
            )

        for key, value in payload.dict(exclude_unset=True).items():
            setattr(holiday, key, value)

        db.commit()
        db.refresh(holiday)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Holiday updated successfully",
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
