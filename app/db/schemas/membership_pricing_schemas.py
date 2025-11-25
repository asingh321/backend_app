from pydantic import BaseModel
from typing import Optional

class MembershipPricingBase(BaseModel):
    membership_id: int
    service_id: int
    special_price: Optional[float] = None
    is_free: bool = False

class MembershipPricingCreate(MembershipPricingBase):
    pass

class MembershipPricingUpdate(BaseModel):
    special_price: Optional[float] = None
    is_free: Optional[bool] = None

class MembershipPricingOut(MembershipPricingBase):
    id: int

    class Config:
        from_attributes = True