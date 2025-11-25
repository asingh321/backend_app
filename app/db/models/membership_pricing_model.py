from sqlalchemy import Column, Integer, ForeignKey, Float, Boolean,UniqueConstraint
from sqlalchemy.orm import relationship
from app.db.database import Base



class MembershipPricing(Base):
    __tablename__ = "membership_pricing"

    id = Column(Integer, primary_key=True, autoincrement=True)
    membership_id = Column(Integer, ForeignKey("memberships.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    special_price = Column(Float, nullable=True)
    is_free = Column(Boolean, default=False)
    late_cancellation_fee = Column(Integer, default=0)

    __table_args__ = (
        UniqueConstraint("membership_id", "service_id", name="uq_membership_service"),
    )

    # Relationships
    membership = relationship("Membership", back_populates="service_pricing")
    service = relationship("Service", back_populates="membership_pricing")

    def __repr__(self):
        return f"<MembershipPricing(id={self.id}, membership_id={self.membership_id}, service_id={self.service_id}, special_price={self.special_price}, is_free={self.is_free})>"
