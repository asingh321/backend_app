from sqlalchemy import Column, Integer, ForeignKey, Float, UniqueConstraint
from app.db.database import Base
from sqlalchemy.orm import relationship


class EmployeeService(Base):
    __tablename__ = "employee_service"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    charges = Column(Float, nullable=True)

    __table_args__ = (
        UniqueConstraint("employee_id", "service_id", name="uq_employee_service"),
    )

    employee = relationship("User", back_populates="services")
    service = relationship("Service", back_populates="employee_services")
