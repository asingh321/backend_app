from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_time_model import locationTime
from app.db.schemas.location_time_schemas import LocationTimeCreate, LocationTimeUpdate, LocationTimeOut
import traceback

router = APIRouter(prefix="/location-times", tags=["Location Times"])
# ✅ Read all
@router.get("/")
def get_all_location_times(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    try:
        location_times = db.query(locationTime).offset(skip).limit(limit).all()

        if not location_times:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "No location times found",
                    "data": []
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Location times retrieved successfully",
                "data": [LocationTimeOut.from_orm(lt).dict() for lt in location_times]
            }
        )

    except Exception as e:
        print("❌ Exception in get_all_location_times:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
