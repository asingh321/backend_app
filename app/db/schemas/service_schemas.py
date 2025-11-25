from pydantic import BaseModel
from typing import Optional, Union, List
from app.db.models.service_model import ServiceCategory   # 👈 import enum from models


# class ServiceBase(BaseModel):
#     name: str
#     description: Optional[str] = None
#     price: float
#     guest_price: float = None
#     duration_minutes: int
#     buffer_minutes: int = 0
#     setup_minutes: int = 0
#     teardown_minutes: int = 0
#     cleanup_minutes: int = 0
#     is_yoga: bool = False
#     static_name: Optional[str] = None
#     location_id: int


# class ServiceCreate(ServiceBase):
#     pass


# class ServiceUpdate(BaseModel):
#     name: Optional[str] = None
#     description: Optional[str] = None
#     price: Optional[int] = None
#     guest_price: Optional[int] = None
#     duration_minutes: Optional[int] = None
#     buffer_minutes: Optional[int] = None
#     setup_minutes: Optional[int] = None
#     teardown_minutes: Optional[int] = None
#     cleanup_minutes: Optional[int] = None
#     is_yoga: Optional[bool] = None
#     static_name: Optional[str] = None
#     location_id: Optional[int] = None


# class ServiceOut(ServiceBase):
#     id: int

#     class Config:
#         from_attributes = True


# --- Pydantic Schemas ---
class ServiceBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    guest_price: Optional[float] = None
    category: ServiceCategory
    duration_minutes: int
    cleanup_minutes: int = 0
    location_id: int
    cancellation_window: Optional[int] = None
    booking_email: Optional[str] = None
    cancel_policy: Optional[str] = None
    refund_policy: Optional[str] = None


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    static_name: Optional[str] = None
    price: Optional[float] = None
    guest_price: Optional[float] = None
    category: Optional[ServiceCategory] = None
    duration_minutes: Optional[int] = None
    cleanup_minutes: Optional[int] = None
    location_id: Optional[int] = None
    cancellation_window: Optional[int] = None
    booking_email: Optional[str] = None
    cancel_policy: Optional[str] = None
    refund_policy: Optional[str] = None


class ServiceOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: Union[int, float, None] = None
    guest_price: Union[int, float, None] = None
    is_active: bool
    category: Optional[str] = None


class ServiceListResponse(BaseModel):
    status_code: int
    message: str
    services: List[ServiceOut]