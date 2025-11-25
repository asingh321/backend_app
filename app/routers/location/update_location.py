from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_model import Location
from app.db.schemas.location_schemas import LocationCreate
import traceback

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)


@router.put("/{location_id}")
def update_location(location_id: int, updated_data: LocationCreate, db: Session = Depends(get_db)):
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

        # ✅ Update fields
        for key, value in updated_data.dict().items():
            setattr(location, key, value)

        db.commit()
        db.refresh(location)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Location updated successfully",
                "location": jsonable_encoder(location)
            }
        )

    except Exception as e:
        print("❌ Exception in update_location:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )


