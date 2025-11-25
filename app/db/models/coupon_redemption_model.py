import enum
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum
from datetime import datetime
from app.db.database import Base

class CouponUseType(enum.Enum):
    REGISTRATION = "registration"
    MEMBERSHIP = "membership"
    SERVICE = "service"

class CouponRedemption(Base):
    __tablename__ = "coupon_redemptions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=False)

    use_type = Column(Enum(CouponUseType), nullable=False)
    membership_id = Column(Integer, ForeignKey("memberships.id"), nullable=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)

    used_at = Column(DateTime, default=datetime.utcnow)
