from sqlalchemy import Column, Integer, ForeignKey, Boolean, Date, Time
from app.db.database import Base
from sqlalchemy.orm import relationship


class Slot(Base):
    __tablename__ = "slots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=True)

    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_booked = Column(Boolean, default=False)

    # Relationships
    service = relationship("Service", back_populates="slots")
    location = relationship("Location", back_populates="slots")
    room = relationship("Room", back_populates="slots")
    bookings = relationship("Booking", back_populates="slot")
    
    def __repr__(self):
        return f"<Slot(id={self.id}, date={self.date})>"
