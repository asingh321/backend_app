from typing import List
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_model import Location
from app.db.schemas.location_schemas import LocationOut
import traceback

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)

@router.get("/")
def get_locations(db: Session = Depends(get_db)):
    try:
        locations = db.query(Location).all()
        if not locations:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "No locations found"
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Locations retrieved successfully",
                "locations": jsonable_encoder(locations)
            }
        )

    except Exception as e:
        print("❌ Exception in get_locations:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
