from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_model import Location
import traceback

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)


@router.get("/{location_id}")
def get_location_by_id(location_id: int, db: Session = Depends(get_db)):
    try:
        location = db.query(Location).filter(Location.id == location_id).first()
        if not location:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "Location not found"
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Location retrieved successfully",
                "location": jsonable_encoder(location)
            }
        )

    except Exception as e:
        print("❌ Exception in get_location:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
