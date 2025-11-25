from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.service_model import Service
from app.db.schemas.service_schemas import ServiceOut, ServiceUpdate
import traceback

router = APIRouter(tags=["Service"])


@router.put("/services/{service_id}", response_model=ServiceOut)
def update_service(service_id: int, updated: ServiceUpdate, db: Session = Depends(get_db)):
    try:
        service = db.query(Service).filter(Service.id == service_id).first()
        if not service:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Service not found"}
            )
        for key, value in updated.dict(exclude_unset=True).items():
            setattr(service, key, value)
        db.commit()
        db.refresh(service)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Service updated successfully", "service": service.__dict__}
        )
    except Exception as e:
        print("❌ Exception in update_service:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
