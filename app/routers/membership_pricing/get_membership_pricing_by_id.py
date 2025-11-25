from fastapi import APIRouter, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import asc, desc
import traceback
from typing import List

from app.db.database import get_db
from app.db.models.membership_pricing_model import MembershipPricing
from app.db.schemas.membership_pricing_schemas import MembershipPricingCreate, MembershipPricingOut, MembershipPricingUpdate

router = APIRouter(prefix="/membership-pricing", tags=["Membership Pricing"])





@router.get("/", response_model=dict)
def get_membership_pricing_by_id (
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query(None),
    order_by: str = Query("id"),   # default order
    order_dir: str = Query("asc")  # asc or desc
):
    try:
        # ✅ Base query with joins
        query = (
            db.query(MembershipPricing)
            .options(joinedload(MembershipPricing.membership),
                     joinedload(MembershipPricing.service))
        )

        # ✅ Search filter
        if search:
            search = f"%{search}%"
            query = query.join(MembershipPricing.membership).join(MembershipPricing.service).filter(
                (MembershipPricing.membership.has(membership_type.ilike(search))) |
                (MembershipPricing.service.has(name.ilike(search)))
            )

        # ✅ Ordering
        if order_by in ["id", "special_price", "membership_id", "service_id"]:
            column = getattr(MembershipPricing, order_by)
            query = query.order_by(asc(column) if order_dir == "asc" else desc(column))
        else:
            # fallback
            query = query.order_by(MembershipPricing.id.asc())

        # ✅ Pagination
        total = query.count()
        pricing_list = query.offset((page - 1) * per_page).limit(per_page).all()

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
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
                "pricing": enriched,
            }
        )

    except Exception as e:
        print("❌ Exception in get_all_pricing:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
