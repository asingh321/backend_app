from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, DateTime
from app.db.database import Base
from sqlalchemy.orm import relationship


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    short_name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    country = Column(String, nullable=False)
    zip_code = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    latitude = Column(String, nullable=True)
    longitude = Column(String, nullable=True)

    # Relationships
    users = relationship("User", back_populates="location")
    services = relationship("Service", back_populates="location")
    slots = relationship("Slot", back_populates="location")

    def __repr__(self):
        return f"<Location(id={self.id}, name={self.name})>"