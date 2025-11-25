from sqlalchemy import Column, Integer, ForeignKey, Time, Date, String, Boolean
from app.db.database import Base
from sqlalchemy.orm import relationship

class EmployeeSchedule(Base):
    __tablename__ = "employee_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Range or single date
    start_date = Column(Date, nullable=True)  # If null & is_recurring=True, use day_of_week
    end_date = Column(Date, nullable=True)    # Nullable for single-day shifts

    day_of_week = Column(String, nullable=True)  # e.g., "Monday", "Tuesday"

    # Shift timings
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    shift_type = Column(String, nullable=True)  # e.g., "Morning", "Evening", "Night"
    is_recurring = Column(Boolean, default=False)  # True = every week same shift

    # Relationship
  
    employee = relationship("User", back_populates="schedules")