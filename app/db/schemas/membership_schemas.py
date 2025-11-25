from datetime import datetime

from typing import Optional
from pydantic import BaseModel


class MembershipCreate(BaseModel):
    membership_type: str
    membership_price: int
    membership_description: Optional[str] = None
    base_price_yearly: Optional[float] = None
    default_cycle: Optional[str] = "monthly"
    

class MembershipUpdate(BaseModel):
    membership_type: Optional[str] = None
    membership_price: Optional[int] = None
    membership_description: Optional[str] = None
    base_price_yearly: Optional[float] = None
    default_cycle: Optional[str] = None

   

class MembershipOut(BaseModel):
    id: int
    membership_type: str
    membership_price: int
    membership_description: Optional[str] = None
    base_price_yearly: Optional[float] = None
    default_cycle: Optional[str] = None
  
    class Config:
        from_attributes = True