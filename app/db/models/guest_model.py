from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base

class Guest(Base):
    __tablename__ = "guests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=True)
    locations_id = Column(Integer, ForeignKey("locations.id"), nullable=True)
    nominated_by = Column(Integer, ForeignKey("users.id"))
    service_price = Column(Integer, nullable=True)  # Price for the service availed by the guest
   

    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)

    def __repr__(self):
        return f"<Guest(id={self.id}, name={self.name}, email={self.email}, phone={self.phone}, is_active={self.is_active})>"