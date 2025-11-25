from sqlalchemy import Column, Integer, ForeignKey, String, Float, DateTime, Enum
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime
import enum


class LedgerType(enum.Enum):
    debit = "debit"   # money deducted from user
    credit = "credit" # money refunded / reversed / added


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    entry_type = Column(Enum(LedgerType), nullable=False)   # debit / credit
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="usd")
    description = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    transaction = relationship("Transaction", back_populates="ledger_entries")
    user = relationship("User", back_populates="ledger_entries")
