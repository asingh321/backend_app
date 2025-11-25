from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_model import Location
import traceback

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)

@router.delete("/{location_id}")
def delete_location(location_id: int, db: Session = Depends(get_db)):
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

        db.delete(location)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Location deleted successfully",
                "deleted_id": location_id
            }
        )

    except Exception as e:
        print("❌ Exception in delete_location:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
