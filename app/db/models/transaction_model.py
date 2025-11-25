from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    description = Column(String, nullable=True)  # e.g. "Booking for Yoga on 2025-09-01 at 10:00"
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="usd")
    payment_attempted = Column(Float, default=False)

    # ✅ Add this column to store Stripe PaymentIntent ID
    stripe_payment_intent_id = Column(String, nullable=True)
    status = Column(String, default="due")  # 'due', 'paid', 'failed'
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    booking = relationship("Booking", back_populates="transactions")
    user = relationship("User", back_populates="transactions")
    ledger_entries = relationship("Payment", back_populates="transaction", cascade="all, delete-orphan")