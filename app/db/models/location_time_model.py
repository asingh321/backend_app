from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, Time
from app.db.database import Base

class locationTime(Base):
    __tablename__ = "location_times"

    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    day_of_week = Column(String, nullable=False)  # e.g., 'Monday', 'Tuesday'
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_available = Column(Boolean, default=True)
    is_holiday = Column(Boolean, default=False)

    def __repr__(self):
        return f"<LocationTime(id={self.id}, location_id={self.location_id}, day_of_week={self.day_of_week}, start_time={self.start_time}, end_time={self.end_time}, is_available={self.is_available}, is_holiday={self.is_holiday})>"