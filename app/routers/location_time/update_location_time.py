from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_time_model import locationTime
from app.db.schemas.location_time_schemas import LocationTimeCreate, LocationTimeUpdate, LocationTimeOut
import traceback

router = APIRouter(prefix="/location-times", tags=["Location Times"])

# ✅ Update
@router.put("/{location_time_id}")
def update_location_time(location_time_id: int, data: LocationTimeUpdate, db: Session = Depends(get_db)):
    try:
        obj = db.query(locationTime).filter(locationTime.id == location_time_id).first()

        if not obj:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "LocationTime not found"
                }
            )

        for field, value in data.dict().items():
            setattr(obj, field, value)

        db.commit()
        db.refresh(obj)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "LocationTime updated successfully",
                "data": LocationTimeOut.from_orm(obj).dict()
            }
        )

    except Exception as e:
        print("❌ Exception in update_location_time:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
