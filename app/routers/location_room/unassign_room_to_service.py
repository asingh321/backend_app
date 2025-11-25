from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.location_room_model import Room, RoomService
from app.db.models.service_model import Service
import traceback

router = APIRouter(prefix="/rooms", tags=["Room"])


@router.delete("/{room_id}/unassign-service/{service_id}")
def unassign_room_to_service(room_id: int, service_id: int, db: Session = Depends(get_db)):
    try:
        # ✅ Check room and service exist
        room = db.query(Room).filter(Room.id == room_id).first()
        service = db.query(Service).filter(Service.id == service_id).first()

        if not room or not service:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "Room or Service not found"
                }
            )

        # ✅ Check if assigned
        if service in room.services:
            room.services.remove(service)
            db.commit()

            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "status_code": 200,
                    "message": f"Service {service_id} unassigned from Room {room_id} successfully",
                    "unassigned": {
                        "room_id": room_id,
                        "service_id": service_id
                    }
                }
            )

        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "status_code": 404,
                "message": "Service not assigned to this room"
            }
        )

    except Exception as e:
        print("❌ Exception in unassign_service:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
