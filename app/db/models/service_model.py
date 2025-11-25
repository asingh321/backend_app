from sqlalchemy import Column, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.db.database import Base


from sqlalchemy import Enum
import enum

class ServiceCategory(enum.Enum):
    TREATMENT = "treatment" # paid treatment, like Massage, T-shock therpy, Contourlight, etc.
    THERAPY = "therapy" # free therapy, like Infrared Sauna, Float, etc.
    CLASS = "class" # paid or free class, like Yoga, Meditation, etc.


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=True)
    static_name = Column(String, nullable=True)
    price = Column(Integer, nullable=False)
    guest_price = Column(Integer, nullable=True)
    category = Column(Enum(ServiceCategory), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    prep_minutes = Column(Integer, default=0)
    cleanup_minutes = Column(Integer, default=0)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    cancellation_window = Column(Integer, default=0)
    booking_email = Column(String, nullable=True)
    cancel_policy = Column(String, nullable=True)
    refund_policy = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    image_url = Column(String, nullable=True)

    # Relationships
    location = relationship("Location", back_populates="services")
    membership_pricing = relationship("MembershipPricing", back_populates="service")
    room_services = relationship("RoomService", back_populates="service", overlaps="rooms,room_services")
    slots = relationship("Slot", back_populates="service")
    employee_services = relationship("EmployeeService", back_populates="service")
    rooms = relationship(
        "Room",
        secondary="room_services",
        back_populates="services",
        overlaps="room_services,service"
    )

    def __repr__(self):
        return f"<Service(id={self.id}, name={self.name})>"