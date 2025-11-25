from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from typing import List

from app.db.database import get_db
from app.db.models.membership_pricing_model import MembershipPricing
from app.db.schemas.membership_pricing_schemas import MembershipPricingCreate, MembershipPricingOut, MembershipPricingUpdate

router = APIRouter(prefix="/membership-pricing", tags=["Membership Pricing"])


@router.post("/", response_model=MembershipPricingOut)
def create_membership_pricing(data: MembershipPricingCreate, db: Session = Depends(get_db)):
    try:
        pricing = MembershipPricing(**data.dict())
        db.add(pricing)
        db.commit()
        db.refresh(pricing)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status_code": 201,
                "message": "Membership pricing created successfully",
                "pricing": MembershipPricingOut.model_validate(pricing).model_dump()
            }
        )
    except Exception as e:
        print("❌ Exception in create_membership_pricing:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )