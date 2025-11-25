from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from typing import List

from app.db.database import get_db
from app.db.models.membership_pricing_model import MembershipPricing
from app.db.schemas.membership_pricing_schemas import MembershipPricingCreate, MembershipPricingOut, MembershipPricingUpdate

router = APIRouter(prefix="/membership-pricing", tags=["Membership Pricing"])

@router.put("/{pricing_id}", response_model=MembershipPricingOut)
def update_membership_pricing(pricing_id: int, data: MembershipPricingUpdate, db: Session = Depends(get_db)):
    try:
        pricing = db.query(MembershipPricing).filter(MembershipPricing.id == pricing_id).first()
        if not pricing:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Membership pricing not found"}
            )

        for key, value in data.dict(exclude_unset=True).items():
            setattr(pricing, key, value)

        db.commit()
        db.refresh(pricing)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "Membership pricing updated successfully",
                "pricing": MembershipPricingOut.model_validate(pricing).model_dump()
            }
        )
    except Exception as e:
        print("❌ Exception in update_pricing:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
