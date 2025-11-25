from sqlalchemy import Column, Integer, String, ForeignKey,Boolean
from app.db.database import Base
from sqlalchemy.orm import relationship


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Track employee
    status = Column(String, default='booked')  # booked/cancelled
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    guest_id = Column(Integer, ForeignKey("guests.id"), nullable=True)  # Optional guest
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False) 
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=True)  # Optional room
    is_present = Column(Boolean, default=False) # Attendance tracking
    is_deleted = Column(Boolean, default=False) # Soft delete flag

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="bookings")        # customer
    employee = relationship("User", foreign_keys=[employee_id])                           # staff/employee
    slot = relationship("Slot", back_populates="bookings")
    transactions = relationship("Transaction", back_populates="booking")
