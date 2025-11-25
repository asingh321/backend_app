from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload
import traceback
from typing import List

from app.db.database import get_db
from app.db.models.membership_pricing_model import MembershipPricing
from app.db.schemas.membership_pricing_schemas import MembershipPricingCreate, MembershipPricingOut, MembershipPricingUpdate

router = APIRouter(prefix="/membership-pricing", tags=["Membership Pricing"])

@router.get("/", response_model=dict)
def get_all_membership_pricing(db: Session = Depends(get_db)):
    try:
        pricing_list = (
            db.query(MembershipPricing)
            .options(joinedload(MembershipPricing.membership),
                     joinedload(MembershipPricing.service))
            .all()
        )

        if not pricing_list:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "No membership pricing found", "pricing": []}
            )

        enriched = []
        for p in pricing_list:
            enriched.append({
                "id": p.id,
                "membership_id": p.membership_id,
                "membership_type": p.membership.membership_type if p.membership else None,
                "service_id": p.service_id,
                "service_name": p.service.name if p.service else None,
                "special_price": p.special_price,
                "is_free": p.is_free
            })

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Membership pricing retrieved successfully",
                "pricing": enriched
            }
        )
    except Exception as e:
        print("❌ Exception in get_all_pricing:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
