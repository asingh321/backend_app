from typing import List
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_room_model import Room, RoomService
from app.db.models.service_model import Service
import traceback

router = APIRouter(prefix="/rooms", tags=["Room"])


@router.get("/")
def get_rooms(db: Session = Depends(get_db)):
    try:
        rooms = db.query(Room).all()
        if not rooms:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "No rooms found",
                    "rooms": []
                }
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Rooms retrieved successfully",
                "rooms": jsonable_encoder(rooms)
            }
        )

    except Exception as e:
        print("❌ Exception in get_rooms:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
