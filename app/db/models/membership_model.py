from sqlalchemy import Column, Integer, String, Boolean, DateTime,Float
from app.db.database import Base
from sqlalchemy.orm import relationship


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    membership_type = Column(String, nullable=False, unique=True)
    membership_description = Column(String, nullable=True)
    membership_price = Column(Float, nullable=False)
    base_price_yearly = Column(Float, nullable=True)
    default_cycle = Column(String, default="monthly")
    is_active = Column(Boolean, default=True)

    # Relationships
    service_pricing = relationship("MembershipPricing", back_populates="membership")
    users = relationship("User", back_populates="memberships")
    user_memberships = relationship("UserMembership", back_populates="membership")

    def __repr__(self):
        return f"<Membership(id={self.id}, type={self.membership_type}, price={self.membership_price})>"
