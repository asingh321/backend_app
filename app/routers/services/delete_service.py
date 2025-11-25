from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.service_model import Service
import traceback

router = APIRouter(tags=["Service"])

@router.delete("/services/{service_id}")
def delete_service(service_id: int, db: Session = Depends(get_db)):
    try:
        service = db.query(Service).filter(Service.id == service_id).first()
        if not service:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Service not found"}
            )
        db.delete(service)
        db.commit()
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Service deleted successfully"}
        )
    except Exception as e:
        print("❌ Exception in delete_service:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
