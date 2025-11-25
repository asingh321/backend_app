from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.service_model import Service
from app.db.schemas.service_schemas import ServiceCreate, ServiceOut
import traceback

router = APIRouter(tags=["Service"])


@router.post("/services", response_model=ServiceOut)
def create_service(service: ServiceCreate, db: Session = Depends(get_db)):
    try:
        static_name = service.name.upper().replace(" ", "_")
        db_service = Service(**service.dict(), static_name=static_name)
        db.add(db_service)
        db.commit()
        db.refresh(db_service)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"status_code": 201, "message": "Service created successfully", "service": db_service.__dict__}
        )
    except Exception as e:
        print("❌ Exception in create_service:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
