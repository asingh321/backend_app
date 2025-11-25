from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.db.database import Base

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"))

    # Relationships
    services = relationship("Service", secondary="room_services", back_populates="rooms",overlaps="room_services,service")
    room_services = relationship("RoomService", back_populates="room")
    slots = relationship("Slot", back_populates="room")


# ---------------- RoomService ----------------
class RoomService(Base):
    __tablename__ = "room_services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"))
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"))

    room = relationship("Room", back_populates="room_services", overlaps="services,rooms")
    service = relationship("Service", back_populates="room_services", overlaps="rooms,services")
