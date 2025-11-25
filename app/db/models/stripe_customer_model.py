from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime


class StripeCustomer(Base):
    __tablename__ = "stripe_customers"

    id = Column(Integer, primary_key=True, index=True)
    
    # Local app user (link with your main user table)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    # Stripe IDs
    stripe_customer_id = Column(String, nullable=False, unique=True)   # cus_xxx
    payment_method = Column(String, nullable=True)             # pm_xxx
    subscription_id = Column(String, nullable=True)                    # sub_xxx
    payment_intent_id = Column(String, nullable=True)                  # pi_xxx

    currency = Column(String, default="usd")

    # Relationships
    user = relationship("User", back_populates="stripe_customer")
