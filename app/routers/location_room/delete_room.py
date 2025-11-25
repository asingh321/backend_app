from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_room_model import Room
from app.db.schemas.location_room_schemas import RoomUpdate
import traceback

router = APIRouter(prefix="/rooms", tags=["Room"])


@router.delete("/{room_id}")
def delete_room(room_id: int, db: Session = Depends(get_db)):
    try:
        room = db.query(Room).filter(Room.id == room_id).first()
        if not room:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "Room not found"
                }
            )

        db.delete(room)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Room deleted successfully",
                "deleted_id": room_id
            }
        )

    except Exception as e:
        print("❌ Exception in delete_room:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
