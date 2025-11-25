from typing import Optional
from decimal import Decimal

from fastapi import status, Depends, APIRouter
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select

from app.db.database import get_db
from app.db.models.service_model import Service, ServiceCategory  # adjust imports as per your project
from app.db.models.user_model import User
from app.db.models.membership_pricing_model import MembershipPricing  # adjust import
import traceback
from app.db.schemas.service_schemas import ServiceListResponse, ServiceOut

router = APIRouter(tags=["Service"])


@router.get("/services")
def get_all_services(db: Session = Depends(get_db), user_id: Optional[int] = None):
    try:
        services = db.query(Service).filter_by(is_active=True).all()
        if not services:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "No services found", "services": []}
            )

        membership_id = None
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if user and user.memberships_id:
                membership_id = user.memberships_id

        result = []
        for s in services:
            price_to_show = None
            if membership_id:
                mp = db.query(MembershipPricing).filter_by(
                    membership_id=membership_id, service_id=s.id
                ).first()
                if mp:
                    price_to_show = 0 if mp.is_free else (mp.special_price if mp.special_price is not None else s.price)
                else:
                    price_to_show = s.price
            else:
                price_to_show = s.guest_price

            # ✅ Fixed category (enum → string)
            service_dict = {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "price": price_to_show,
                "guest_price": s.guest_price,
                "is_active": s.is_active,
                "category": s.category.value if s.category else None
            }

            result.append(service_dict)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Services retrieved successfully", "services": result}
        )

    except Exception as e:
        print("❌ Exception in get_all_services:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )


