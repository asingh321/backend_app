from sqlalchemy import Column, Integer, String, Date, ForeignKey, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.database import Base

class Holiday(Base):
    __tablename__ = "holidays"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)   # Holiday name/title
    date = Column(Date, nullable=False, index=True)
    reason = Column(String(255), nullable=True)
    
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False, index=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return (
            f"<Holiday(id={self.id}, title={self.title}, "
            f"date={self.date}, location_id={self.location_id})>"
        )
