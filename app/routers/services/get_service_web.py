
from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models.service_model import Service  # adjust imports as per your project
from app.db.schemas.service_schemas import ServiceListResponse, ServiceOut


router = APIRouter(tags=["Service"])

# For admin/web
@router.get("/web", response_model=ServiceListResponse, tags=["Service"])
def get_admin_services(db: Session = Depends(get_db)):
    services = db.query(Service).filter_by(is_active=True).all()
    result = [
        ServiceOut(
            id=s.id,
            name=s.name,
            description=s.description,
            price=s.price,  # always base price for admin
            guest_price=s.guest_price,
            is_active=s.is_active,
            category=s.category.value if s.category else None
        )
        for s in services
    ]
    return {"status_code": 200, "message": "Services retrieved successfully", "services": result}