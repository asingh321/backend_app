from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Enum
from datetime import datetime
import enum
from app.db.database import Base

class CouponType(enum.Enum):
    PERCENTAGE = "percentage"
    FIXED = "fixed"

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, nullable=False)
    description = Column(String(255), nullable=True)

    coupon_type = Column(Enum(CouponType), default=CouponType.FIXED)  # % or fixed amount
    value = Column(Float, nullable=False)  # 10.0 for $10 or 10% based on type

    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)

    valid_from = Column(DateTime, default=datetime.utcnow)
    valid_to = Column(DateTime, nullable=True)

    usage_limit = Column(Integer, nullable=True)      # total times it can be used
    used_count = Column(Integer, default=0)           # how many times it was used

    apply_on = Column(String(50), default="all")  # 'registration', 'membership', 'service', 'all'

