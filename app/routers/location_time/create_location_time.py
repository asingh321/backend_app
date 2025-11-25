from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_time_model import locationTime
from app.db.schemas.location_time_schemas import LocationTimeCreate, LocationTimeUpdate, LocationTimeOut
import traceback

router = APIRouter(prefix="/location-times", tags=["Location Times"])

# ✅ Create
@router.post("/")
def create_location_time(data: LocationTimeCreate, db: Session = Depends(get_db)):
    try:
        location_time = locationTime(**data.dict())
        db.add(location_time)
        db.commit()
        db.refresh(location_time)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Location time created successfully",
                "data": LocationTimeOut.from_orm(location_time).dict()
            }
        )

    except Exception as e:
        print("❌ Exception in create_location_time:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
