from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base
import datetime


class UserMembership(Base):
    __tablename__ = "user_memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    membership_id = Column(Integer, ForeignKey("memberships.id"), nullable=False)
    start_date = Column(DateTime, default=datetime.datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    price_at_join = Column(Float, nullable=False)
    billing_cycle = Column(String, default="monthly")
    is_active = Column(Boolean, default=True)
    membership_status = Column(String, default="inactive")  # e.g., active, expired, cancelled
    first_billing_done = Column(Boolean, default=True)
    # Relationships
    user = relationship("User", back_populates="user_memberships")
    membership = relationship("Membership", back_populates="user_memberships")

    def __repr__(self):
        return f"<UserMembership(user_id={self.user_id}, membership_id={self.membership_id})>"
