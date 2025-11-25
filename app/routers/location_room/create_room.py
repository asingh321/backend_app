from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_room_model import Room, RoomService
from app.db.models.service_model import Service
from app.db.schemas.location_room_schemas import RoomCreate, RoomUpdate, RoomOut
import traceback
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

router = APIRouter(prefix="/rooms", tags=["Room"])

@router.post("/")
def create_room(room: RoomCreate, db: Session = Depends(get_db)):
    try:
        db_room = Room(**room.dict())
        db.add(db_room)
        db.commit()
        db.refresh(db_room)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Room created successfully",
                "room": jsonable_encoder(db_room)
            }
        )

    except Exception as e:
        print("❌ Exception in create_room:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )